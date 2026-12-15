"""Turn the US list (organisations only) and GLEIF relationship records into one graph file.
Run: python -I graph.py   (writes out/edges.json; format described in README.md)

Only OFAC records whose entity type is Entity are read. People, vessels and aircraft are skipped, and any
link that touches them is dropped. No name and no street text is written out."""
import hashlib
import importlib.util
import json
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAG = HERE.parent / "sanctions-lag"
sys.path.insert(0, str(HERE.parent))
import plate_kit  # noqa: E402

FORMAT = 1
EDGES = HERE / "out" / "edges.json"
US_XML = LAG / "raw" / "us.xml"
RELATION = {"Owned or Controlled By": "OWNED_BY", "Providing support to": "SUPPORTS",
            "Acting for or on behalf of": "ACTS_FOR", "Owns, controls, or operates": "LINKED", "Associate Of": "LINKED"}
GLEIF_KEYS = {"direct-parent": ("direct", True), "ultimate-parent": ("ultimate", True), "direct-children": ("direct", False)}


def lag():
    """The loaders of ../sanctions-lag/build.py, imported by path so nothing is copied."""
    spec = importlib.util.spec_from_file_location("sanctions_lag_build", LAG / "build.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def clean(s):
    s = unicodedata.normalize("NFKD", (s or "").casefold())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return " ".join(re.sub(r"[^\w]+", " ", s).split())


def address_key(parts, country):
    """Hash of the normalised address, or None when there is no street line."""
    street = " ".join(clean(parts.get(t)) for t in ("ADDRESS1", "ADDRESS2", "ADDRESS3")).strip()
    if not street:
        return None
    text = "|".join([street, clean(parts.get("CITY")), clean(parts.get("STATE/PROVINCE")), clean(parts.get("POSTAL CODE")), clean(country)])
    return "addr:" + hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def read_us(path, inns):
    """-> (nodes {id: node}, links [(src id, dst id, type, ofac type)], addresses {key: country}, all entity types {id: type})."""
    nodes, links, addresses, types = {}, [], {}, {}
    for _, el in ET.iterparse(path, events=("end",)):
        tag = el.tag.split("}")[-1]
        if tag != "entity":
            continue
        ns = el.tag[: -len(tag)]
        eid, etype = el.get("id"), el.findtext(f"{ns}generalInfo/{ns}entityType") or ""
        types[eid] = etype
        if etype == "Entity":
            dates = [x.get("datePublished") for x in el.iter(f"{ns}sanctionsList") if x.get("datePublished")]
            numbers, lei = set(), None
            for doc in el.iter(f"{ns}identityDocument"):
                kind, number = (doc.findtext(f"{ns}type") or ""), (doc.findtext(f"{ns}documentNumber") or "").strip()
                if "tax id" in kind.lower() and doc.findtext(f"{ns}issuingCountry") == "Russia":
                    numbers |= inns(number)
                if kind == "Legal Entity Number" and re.match(r"[0-9A-Z]{18}\d\d$", number):
                    lei = number
            country, keys = None, set()
            for a in el.iter(f"{ns}address"):
                c = a.findtext(f"{ns}country")
                country = country or c
                for tr in a.iter(f"{ns}translation"):
                    parts = {p.findtext(f"{ns}type"): (p.findtext(f"{ns}value") or "") for p in tr.iter(f"{ns}addressPart")}
                    key = address_key(parts, c)
                    if key:
                        keys.add(key)
                        addresses[key] = c
            nodes[eid] = {"key": f"ofac:{eid}", "ofac_id": eid, "inn": sorted(numbers), "lei": lei, "country": country,
                          "us_date": min(dates)[:10] if dates else None, "uk_date": None, "eu_date": None,
                          "programmes": sorted({p.text for p in el.iter(f"{ns}sanctionsProgram") if p.text}), "listed_us": True,
                          "_addr": sorted(keys)}
            for r in el.iter(f"{ns}relationship"):
                kind = RELATION.get(r.findtext(f"{ns}type") or "")
                other = r.find(f"{ns}relatedEntity")
                if kind and other is not None:
                    links.append((eid, other.get("entityId"), kind, r.findtext(f"{ns}type")))
        el.clear()
    return nodes, links, addresses, types


def earliest_by_inn(entries, by_inn):
    return {inn: r["date"] for inn, r in by_inn(entries).items()}


def gleif_edges(raw_dir, lei_to_key):
    """GLEIF relationship records -> [(child key, parent key, kind)], using LEI codes only."""
    out = set()
    for f in sorted(raw_dir.glob("rel-*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))["data"]
        for rec in data if isinstance(data, list) else [data]:
            a = rec.get("attributes", {}).get("relationship", {})
            child, parent = a.get("startNode", {}).get("id"), a.get("endNode", {}).get("id")
            if rec.get("attributes", {}).get("relationship", {}).get("status") not in (None, "ACTIVE"):
                continue
            kind = "ultimate" if "ULTIMATE" in (a.get("type") or "") else "direct"
            if child and parent and child != parent:
                out.add((child, parent, kind))
    return sorted(out)


def build():
    mod = lag()
    nodes, links, addresses, types = read_us(US_XML, mod.inns)
    uk = mod.by_inn(mod.dated(mod.read_uk(LAG / "raw" / "uk.xml")))
    eu = mod.by_inn(mod.dated(mod.read_eu(LAG / "raw" / "eu.csv")))
    for n in nodes.values():
        for inn in n["inn"]:
            for src, field in ((uk, "uk_date"), (eu, "eu_date")):
                if inn in src:
                    d = src[inn]["date"].isoformat()
                    n[field] = min(n[field] or d, d)
    lei_key = {n["lei"]: n["key"] for n in nodes.values() if n["lei"]}
    edges, dropped = set(), {"to_non_entity": 0, "unknown": 0}
    for a, b, kind, ofac_type in links:
        if types.get(b) != "Entity":
            dropped["to_non_entity" if b in types else "unknown"] += 1
            continue
        edges.add((kind, f"ofac:{a}", f"ofac:{b}", ofac_type if kind == "LINKED" else None, None))
    gleif_nodes = {}
    for child, parent, kind in gleif_edges(HERE / "raw", lei_key):
        ends = []
        for lei in (child, parent):
            if lei in lei_key:
                ends.append(lei_key[lei])
            else:
                gleif_nodes[lei] = {"key": f"lei:{lei}", "ofac_id": None, "inn": [], "lei": lei, "country": None, "us_date": None,
                                    "uk_date": None, "eu_date": None, "programmes": [], "listed_us": False}
                ends.append(f"lei:{lei}")
        edges.add(("CONSOLIDATED_BY", ends[0], ends[1], None, kind))
    # An address held by one organisation can never be shared, so it is left out.
    held = {}
    for n in nodes.values():
        for key in n["_addr"]:
            held[key] = held.get(key, 0) + 1
    addresses = {k: c for k, c in addresses.items() if held[k] > 1}
    for n in nodes.values():
        for key in n["_addr"]:
            if key in addresses:
                edges.add(("AT", n["key"], key, None, None))
    out_edges = []
    for kind, a, b, ofac_type, gkind in sorted(edges, key=lambda e: tuple(x or "" for x in e)):
        e = {"type": kind, "src": a, "dst": b}
        if ofac_type:
            e["ofac_type"] = ofac_type
        if gkind:
            e["kind"] = gkind
        out_edges.append(e)
    node_list = [{k: v for k, v in n.items() if not k.startswith("_")} for n in sorted(nodes.values(), key=lambda n: int(n["ofac_id"]))]
    node_list += [gleif_nodes[k] for k in sorted(gleif_nodes)]
    counts = {"nodes": len(node_list), "listed_organisations": len(nodes), "gleif_only_nodes": len(gleif_nodes), "addresses": len(addresses),
              "edges_by_type": {t: sum(e["type"] == t for e in out_edges) for t in sorted({e["type"] for e in out_edges})},
              "ofac_links_dropped": dropped}
    return {"format": FORMAT, "nodes": node_list, "addresses": [{"key": k, "country": addresses[k]} for k in sorted(addresses)],
            "edges": out_edges, "summary": counts}


def write(g):
    """One record per line so a change shows up as a small diff. No names anywhere."""
    EDGES.parent.mkdir(exist_ok=True)
    dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
    lines = ['{"format":%d,' % g["format"]]
    for name in ("nodes", "addresses", "edges"):
        lines.append(f'"{name}":[')
        lines.append(",\n".join(dump(x) for x in g[name]))
        lines.append("],")
    lines.append('"summary":' + dump(g["summary"]) + "}")
    EDGES.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def load(path=EDGES):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def listed_leis():
    """{LEI: US entry id} for organisations."""
    return {n["lei"]: n["ofac_id"] for n in read_us(US_XML, lambda s: set())[0].values() if n["lei"]}


if __name__ == "__main__":
    g = build()
    write(g)
    print(json.dumps(g["summary"], indent=1))
