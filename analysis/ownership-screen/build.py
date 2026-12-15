"""Read raw/, screen Ericsson's LEI-registered companies against four lists. Run: python -I build.py"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW, OUT = HERE / "raw", HERE / "out"
sys.path.insert(0, str(HERE))  # python -I leaves the script folder off the path
import screen  # noqa: E402

csv.field_size_limit(10_000_000)
BRANDS = ("ericsson", "vonage", "iconectiv")  # a wider sweep, to see what strict matching could have missed


def load(name):
    return json.loads((RAW / name).read_text(encoding="utf-8"))


def write_json(name, obj):
    (OUT / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def company(rec, relation):
    e = rec["attributes"]["entity"]
    others = [o["name"] for k in ("otherNames", "transliteratedOtherNames") for o in e.get(k) or []
              if o.get("type") != "PREVIOUS_LEGAL_NAME"]
    previous = [o["name"] for o in e.get("otherNames") or [] if o.get("type") == "PREVIOUS_LEGAL_NAME"]
    return {"lei": rec["attributes"]["lei"], "name": e["legalName"]["name"], "other_names": others,
            "previous_names": previous, "country": e["legalAddress"]["country"], "relation": relation,
            "registration": rec["attributes"]["registration"]["status"]}


def tree():
    companies = {}
    for file, relation in (("gleif-ultimate.json", "ultimate"), ("gleif-direct.json", "direct")):
        doc = load(file)
        assert len(doc["data"]) == doc["meta"]["pagination"]["total"], f"{file} is not complete"
        for rec in doc["data"]:
            c = company(rec, relation)
            companies[c["lei"]] = c
    parent = company(load("gleif-parent.json")["data"], "parent")
    return parent, sorted(companies.values(), key=lambda c: c["name"].casefold())


def eu_entities():
    """{entry id: [names]} for organisations on the EU list, from the file ../sanctions-lag downloaded."""
    out = {}
    with open(HERE.parent / "sanctions-lag" / "raw" / "eu.csv", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f, delimiter=";"):
            if row["Entity_SubjectType"] == "E" and row["NameAlias_WholeName"]:
                out.setdefault(row["Entity_LogicalId"], []).append(row["NameAlias_WholeName"])
    return out


def main():
    OUT.mkdir(exist_ok=True)
    uk = screen.uk(RAW / "uk.xml")
    un = screen.un(RAW / "un.xml")
    ofac = screen.ofac(RAW / "SDN.CSV", RAW / "ALT.CSV")
    lists = {"OFAC SDN": ofac, "UK": {k: v["names"] for k, v in uk.items()}, "UN": un, "EU": eu_entities()}
    idx = screen.index(lists)
    parent, children = tree()

    results = []
    for c in [parent] + children:
        exact, review = [], []
        for name in [c["name"]] + c["other_names"] + c["previous_names"]:
            e, r = screen.screen(name, idx)
            exact += [x for x in e if x not in exact]
            review += [x for x in r if x not in review]
        results.append({**c, "exact": exact, "review": review})

    sweep = sorted({(lst, key, listed) for lst, key, listed, n in idx if any(b in n.split() for b in BRANDS)})
    with_ref = [v for v in uk.values() if v["un"]]
    joined = sum(v["un"].rstrip(".") in un for v in with_ref)
    summary = {
        "lists": {name: {"entities": len(entries), "names": sum(map(len, entries.values()))} for name, entries in lists.items()},
        "names_total": len(idx),
        "companies_screened": len(results),
        "subsidiaries": len(children),
        "direct": sum(c["relation"] == "direct" for c in children),
        "registrations": dict(Counter(c["registration"] for c in children)),
        "countries": dict(sorted(Counter(c["country"] for c in children).items(), key=lambda kv: (-kv[1], kv[0]))),
        "country_count": len({c["country"] for c in children}),
        "with_exact": sum(bool(r["exact"]) for r in results),
        "with_review": sum(bool(r["review"]) for r in results),
        "sweep_words": list(BRANDS),
        "sweep_hits": [{"list": a, "id": b, "listed_name": c} for a, b, c in sweep],
        "uk_with_un_reference": len(with_ref),
        "uk_un_reference_found_in_un": joined,
    }
    write_json("tree.json", results)
    write_json("summary.json", summary)
    print(json.dumps(summary, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
