"""Reviewer checks for the Sudan entry. Exit code 0 when all pass. Run after fetch.py and build.py."""
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # python -I leaves the script folder off the path
import build  # noqa: E402

MD = HERE.parents[1] / "src" / "content" / "work" / "sudan-conflict.md"
failures = []


def check(ok, label):
    print(("PASS " if ok else "FAIL ") + label)
    if not ok:
        failures.append(label)


def numbers_in(obj):
    if isinstance(obj, bool):
        return set()
    if isinstance(obj, (int, float)):
        return {float(obj)}
    if isinstance(obj, dict):
        return set().union(*[numbers_in(v) for v in obj.values()]) if obj else set()
    if isinstance(obj, list):
        return set().union(*[numbers_in(v) for v in obj]) if obj else set()
    return set()


def prose_numbers(md):
    """Numbers claimed by the page. Left out: the Sources section, links and HTML tags, dates, years,
    plate numbers, dataset versions, the licence version and file paths."""
    md = md.split("\n## Sources")[0]
    md = re.sub(r"<sup>.*?</sup>|<img[^>]*>|<[^>]+>|\]\([^)]*\)|https?://\S+|analysis/\S+", " ", md)
    md = re.sub(r"\bpp?\. \d+(?:\s*(?:to|and)\s*\d+)?", " ", md)  # codebook page references
    months = "January|February|March|April|May|June|July|August|September|October|November|December"
    md = re.sub(rf"\d{{4}}-\d{{2}}-\d{{2}}|\b\d{{1,2}}(?: to \d{{1,2}})? (?:{months})\b|\b(?:19|20)\d{{2}}\b", " ", md)
    md = re.sub(r"(?i)\bplate[- ]\d+|\bplates: \d+|\border: \d+|26\.\d(?:\.X)?|CC BY 4\.0|`country_id` \d+|\b626\b", " ", md)
    return {float(m.replace(",", "")) for m in re.findall(r"(?<![\w.])\d[\d,]*(?:\.\d+)?(?![\w])", md)}


def main():
    ged = build.read_ged()
    sudan = [r for r in ged if r["country_id"] == build.SUDAN]
    check(len(sudan) > 0 and all(r["country"] == "Sudan" for r in sudan), "Sudan rows exist and are all Sudan (625)")
    check(not any(r["country_id"] == build.SOUTH_SUDAN for r in sudan), "no 626 rows")

    out = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (HERE / "out").glob("*.json")}
    for p in out["provenance"]:
        data = (HERE / "raw" / p["file"]).read_bytes()
        check(hashlib.sha256(data).hexdigest() == p["sha256"], f"checksum {p['file']}")

    levels = [y for y in out["yearly"]] + [t for y in out["yearly"] for t in y["by_type"].values()]
    levels += out["adm1"]["rows"] + out["adm1"]["by_type"] + [out["summary"]["preliminary_2026"]]
    check(all(d["low"] <= d["best"] <= d["high"] for d in levels), "low <= best <= high for every sum")
    bad = [r for r in sudan if not int(r["low"]) <= int(r["best"]) <= int(r["high"])]
    check(len(bad) == out["summary"]["rows_with_best_outside_low_high"],
          f"rows outside their own range: {len(bad)}, counted and disclosed on the page")

    total = out["summary"]["since_war_start"]
    for key in ("events", "best", "low", "high"):
        check(sum(t[key] for t in out["adm1"]["by_type"]) == total[key], f"by-type {key} sums to total")
        check(sum(s[key] for s in out["adm1"]["rows"]) == total[key], f"by-state {key} sums to total")

    cand = build.read_candidate()
    check({r["year"] for r in cand} == {"2026"}, "candidate rows are 2026 only")
    check(max(int(r["year"]) for r in sudan) == 2025 and sum(y["events"] for y in out["yearly"]) == len(sudan),
          "candidate rows are not added into GED totals")

    whole = MD.read_text(encoding="utf-8")
    md = whole.split("<!-- part:violence -->")[1].split("<!-- /part:violence -->")[0]
    known = set().union(*[numbers_in(v) for k, v in out.items() if k != "provenance"])
    # Figures quoted from the Khartoum mortality study (The Lancet Global Health, September 2025), not computed here.
    known |= {61202.0, 22286.0, 209151.0, 26024.0, 12570.0, 58704.0, 20178.0, 95.0}
    months = HERE.parent / "sudan-conflict-months" / "out" / "summary.json"
    known |= numbers_in(json.loads(months.read_text(encoding="utf-8")))
    # The precision plate (plate 6) is drawn by the conflict-dataset-essay folder, from this folder's precision.json.
    for p in (HERE.parent / "conflict-dataset-essay" / "out").glob("*.json"):
        known |= numbers_in(json.loads(p.read_text(encoding="utf-8")))
    missing = sorted(prose_numbers(md) - known)
    check(not missing, f"every number in the .md is in out/*.json (missing: {missing})")
    shared = re.sub(r"(?s)<!-- part:(\w+) -->.*?<!-- /part:\1 -->", " ", whole).split("\n## Method notes")[0]
    for folder in ("conflict-revisions", "displacement", "sudan-funding", "sudan-funding-flows", "appeals-per-person"):
        for p in (HERE.parent / folder / "out").glob("*.json"):
            known |= numbers_in(json.loads(p.read_text(encoding="utf-8")))
    missing = sorted(prose_numbers(shared) - known)
    check(not missing, f"every number outside the four parts is in an output file (missing: {missing})")

    published = md + "".join(p.read_text(encoding="utf-8") for p in (HERE / "out").glob("plate-*.svg"))
    texts = set()
    for r in sudan + cand:
        for field in ("source_headline", "source_article"):
            texts.update(part.strip().lower() for part in r[field].split(";") if len(part.strip()) >= 30)
    low = published.lower()
    check(not any(t in low for t in texts), "no source_headline or source_article text published")
    check("source_headline" not in low and "source_article" not in low, "no source text field names published")

    # Basemap: each labelled town lies inside Sudan's outline. Events outside it are counted, not failed:
    # UCDP coordinates can sit on a border or stand for an area.
    sudan_outline = build.read_basemap()["Sudan"]
    towns = out["towns"]["towns"]
    check(set(towns) == set(build.TOWNS) and all(build.inside_country(t["lon"], t["lat"], sudan_outline) for t in towns.values()),
          "El Fasher, Khartoum and El Geneina lie inside the Sudan outline")
    war = [r for r in sudan if r["date_start"][:10] >= build.WAR_START]
    off = sum(1 for r in war if not build.inside_country(float(r["longitude"]), float(r["latitude"]), sudan_outline))
    check(off == out["towns"]["events_outside_outline"], f"events outside the outline: {off} of {len(war)}, reported, not failed")
    states = out["adm1"]["rows"]
    check(states[-2]["state"] == "No state recorded" and states[-1]["state"] == "All other states"
          and all(d["best"] <= states[0]["best"] for d in states[:10]) and states[:10] == sorted(states[:10], key=lambda d: (-d["best"], d["state"])),
          "the state chart ranks ten named states, then the no-state row, then all other states")
    check(all(a in md for a in ("/work/sudan-conflict/plate-4.svg", "/work/conflict-dataset-essay/plate-1.svg")),
          "the page draws the map (plate 4) and the precision plate (plate 6)")

    yearly = json.loads((HERE / "out" / "yearly.json").read_text(encoding="utf-8"))
    check(sum(r["best"] for r in yearly) == 195546 and yearly[-1]["best"] == 75174,
          "the deaths drawn on the cover art match the page")

    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
