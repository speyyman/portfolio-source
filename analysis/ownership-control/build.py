"""Can the matcher find a listed company from the name the company register holds? Run: python -I build.py"""
import json
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "ownership-screen"))
import plate_kit as k  # noqa: E402
import screen  # noqa: E402
import importlib.util  # noqa: E402

spec = importlib.util.spec_from_file_location("leis", HERE / "fetch.py")
leis = importlib.util.module_from_spec(spec)
spec.loader.exec_module(leis)

LEVELS = ("exact", "review", "missed")


def records():
    out = []
    for p in sorted((HERE / "raw").glob("gleif-*.json")):
        out += json.loads(p.read_text(encoding="utf-8"))["data"]
    return out


def best(names, entry_id, idx):
    """The strongest way any of these names reaches the company's own entry."""
    found = "missed"
    for name in names:
        exact, review = screen.screen(name, idx)
        if any(x["id"] == entry_id for x in exact):
            return "exact"
        if any(x["id"] == entry_id for x in review):
            found = "review"
    return found


def analyse():
    codes = leis.listed_leis()
    ofac = screen.ofac(HERE.parent / "ownership-screen" / "raw" / "SDN.CSV", HERE.parent / "ownership-screen" / "raw" / "ALT.CSV")
    idx = screen.index({"OFAC SDN": ofac})
    out = {way: dict.fromkeys(LEVELS, 0) for way in ("legal_name", "all_names")}
    tested = 0
    script = {kind: {"companies": 0, "exact": 0, "missed": 0} for kind in ("latin", "other")}
    for rec in records():
        code, e = rec["attributes"]["lei"], rec["attributes"]["entity"]
        if codes.get(code) not in ofac:
            continue
        tested += 1
        legal = e["legalName"]["name"]
        kind = "latin" if all("LATIN" in unicodedata.name(c, "") for c in legal if c.isalpha()) else "other"
        how = best([legal], codes[code], idx)
        script[kind]["companies"] += 1
        if how in script[kind]:
            script[kind][how] += 1
        others = [o["name"] for key in ("otherNames", "transliteratedOtherNames") for o in e.get(key) or []]
        out["legal_name"][how] += 1
        out["all_names"][best([e["legalName"]["name"]] + others, codes[code], idx)] += 1
    for way in out.values():
        way["exact_percent"] = round(100 * way["exact"] / tested)
        way["found_percent"] = round(100 * (way["exact"] + way["review"]) / tested)
    return {"leis_on_list": len(codes), "register_records": len(records()), "tested": tested, "legal_name_script": script, **out}


def plate(s):
    w, left = 320, 0
    body, y = [], 0
    for way, label in (("legal_name", "Register's legal name only"), ("all_names", "With the other names it holds")):
        body.append(k.text(0, y + 14, label, k.TEXT))
        y += 22
        for level, text, colour in (("exact", "exact match", k.RECORD), ("review", "held for review", k.METHOD), ("missed", "missed", k.IMAGE)):
            v = s[way][level]
            body += [k.text(left, y + 11, text, size=12), k.rect(130, y + 2, max(v / s["tested"] * 140, 1), 11, colour),
                     k.text(w, y + 11, v, k.TEXT, "end", 12)]
            y += 18
        y += 16
    k.svg(HERE, "control.svg", w, y - 12, "Listed companies found again from the register's names",
          f"Of {s['tested']} listed companies, the legal name gave {s['legal_name']['exact']} exact matches and {s['legal_name']['missed']} misses. "
          f"All names gave {s['all_names']['exact']} exact matches and {s['all_names']['missed']} misses.", body, "ownership-screen")


def main():
    s = analyse()
    k.write_json(HERE, "summary.json", s)
    plate(s)


if __name__ == "__main__":
    main()
