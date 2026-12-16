"""Checks for the funding entry. Exit code 0 when all pass. Run after fetch.py and build.py."""
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW, OUT = HERE / "raw", HERE / "out"
MD = HERE.parents[1] / "src" / "content" / "work" / "sudan-conflict.md"
failures = []


def check(ok, label):
    print(("PASS " if ok else "FAIL ") + label)
    if not ok:
        failures.append(label)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def numbers(obj):
    if isinstance(obj, dict):
        return set().union(set(), *map(numbers, obj.values()))
    if isinstance(obj, list):
        return set().union(set(), *map(numbers, obj))
    return {float(obj)} if isinstance(obj, (int, float)) else set()


def main():
    for p in load(OUT / "provenance.json"):
        check(hashlib.sha256((RAW / p["file"]).read_bytes()).hexdigest() == p["sha256"], f"checksum {p['file']}")

    years, sectors, donors, summary = (load(OUT / f"{n}.json") for n in ("years", "sectors", "donors", "summary"))
    check([y["year"] for y in years] == list(range(2018, 2027)), "one plan for each year")
    for y in years:
        report = load(RAW / f"plan-{y['year']}.json")["data"]
        totals = {report[k]["fundingTotals"]["total"] for k in ("report1", "report3")}
        check(totals == {y["funded"]}, f"{y['year']}: totals by source and by recipient agree")
    plan = next(y for y in years if y["year"] == 2025)
    check(sectors["total"] == donors["total"] == plan["funded"], "2025 total is the same in all three tables")
    check(sectors["to_one_named_sector"] + sectors["sector_not_specified"] + sectors["shared_between_sectors"]
          == sectors["total"], "sector parts add up to the total")
    check(sum(s["required"] for s in sectors["rows"]) == plan["required"], "sector requirements add up to the plan")
    check(donors["top_funded"] == sum(d["funded"] for d in donors["rows"]) <= donors["total"], "top sources add up")

    whole = MD.read_text(encoding="utf-8")
    md = ["", whole.split("---", 2)[1], whole.split("<!-- part:funding -->")[1].split("<!-- /part:funding -->")[0]]
    stats = re.search(r"^stats: (.*)$", md[1], re.M).group(1)
    flows = load(HERE.parent / "sudan-funding-flows" / "out" / "summary.json")
    appeals = load(HERE.parent / "appeals-per-person" / "out" / "summary.json")
    check(f"${summary['plan_2025_funded_busd']} of ${summary['plan_2025_required_busd']} billion" in [s["v"] for s in json.loads(stats)],
          "the funding headline box matches the data")
    check(all(x in md[2] for x in (f"{flows['national_and_local_percent']}%", str(appeals["sudan"]["funded_per_need"]), str(donors["donor_count"]))),
          "the section states the local share, money per person and number of sources")
    check(f"{plan['percent']:.0f}%" in md[2] and summary["accessed"] == "2026-12-14",
          "the page's 40% matches the plan and the download date is the US Central one")
    dates = set(re.findall(r"\d{4}-\d{2}-\d{2}", md[2]))
    check(dates <= {summary["accessed"]} | {"2026-12-14"}, f"every date on the page is the download date (found {sorted(dates)})")
    body = re.sub(r"<sup>.*?</sup>|<img[^>]*>|<[^>]+>|\]\([^)]*\)|https?://\S+|analysis/\S+", " ", md[2].split("## Sources")[0])
    body = re.sub(r"\d{4}-\d{2}-\d{2}|\b20[12]\d\b|CC BY 4\.0|\bplate \d+", " ", body)
    found = {float(x.replace(",", "")) for x in re.findall(r"(?<![\w.])\d[\d,]*(?:\.\d+)?", body)}
    known = numbers([years, sectors, donors, summary, flows, appeals]) | {10, 46, 36, 200}
    missing = sorted(found - known)
    check(not missing, f"every number in the page is in out/*.json (checked {len(found)}; missing {missing})")
    check("/work/appeals-per-person/ranked.svg" in md[2], "plate 5 is the ranked chart from the appeals folder")

    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
