"""Assertions for the entry. Exit code 0 if all pass. Run: python -I check.py"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
MD = HERE.parents[1] / "src" / "content" / "work" / "civil-liberties.md"
fails = []


def check(ok, what):
    print(("PASS " if ok else "FAIL ") + what)
    if not ok:
        fails.append(what)


rows = json.loads((OUT / "changes.json").read_text(encoding="utf-8"))
s = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))
check(all(re.fullmatch("[A-Z]{3}", r["code"]) for r in rows), "no aggregate rows")
check(len({r["code"] for r in rows}) == len(rows), "codes are unique")
check(s["fell"] + s["unclear"] + s["rose"] == s["countries"] == len(rows), "classes add up")
check(all(0 <= r[k] <= 1 for r in rows for k in ("start", "end")), "values within 0..1")
check(all(r[y + "_low"] <= r[y] <= r[y + "_high"] for r in rows for y in ("start", "end")), "each value sits in its range")
check(all((r["class"] == "fell") == (r["end_high"] < r["start_low"]) and (r["class"] == "rose") == (r["end_low"] > r["start_high"]) for r in rows),
      "classes follow the ranges")

known = set()


def collect(v):
    if isinstance(v, dict):
        [collect(x) for x in v.values()]
    elif isinstance(v, list):
        [collect(x) for x in v]
    elif isinstance(v, (int, float)) and not isinstance(v, bool):
        known.add(round(abs(float(v)), 6))


for f in OUT.glob("*.json"):
    if f.name != "provenance.json":
        collect(json.loads(f.read_text(encoding="utf-8")))

collect(json.loads((HERE.parent / "civil-liberties-ranks" / "out" / "summary.json").read_text(encoding="utf-8")))
page_text = MD.read_text(encoding="utf-8")
rose = [r["country"] for r in rows if r["class"] == "rose"]
check(len(rose) == s["rose"] and all(n.replace("The ", "the ") in page_text or n in page_text for n in rose), "the page names every country that clearly rose")
check(all(f.exists() for f in (HERE.parents[1] / "public" / "work" / "civil-liberties").glob("ranks*.svg")) and
      {"ranks.svg", "ranks-narrow.svg"} <= {f.name for f in (HERE.parents[1] / "public" / "work" / "civil-liberties").glob("ranks*.svg")},
      "both rank plates are published")
known |= {68.0, 10.0, 50.0}  # the range width and the two cut-offs quoted in the prose
body = MD.read_text(encoding="utf-8")
body = body.split("\n## Sources")[0].split("\n---\n", 1)[1]
body = re.sub(r"<sup>.*?</sup>|<[^>]*>|\]\([^)]*\)|\d{4}-\d{2}-\d{2}|V-Dem \(2026\)|[Pp]late \d|CC BY(-SA)? 4\.0|\bv16\b", " ", body)
numbers = [n.replace(",", "") for n in re.findall(r"(?<![\w.])\d[\d,]*(?:\.\d+)?", body)]
missing = [n for n in numbers if round(float(n), 6) not in known]
check(not missing, f"every number in the page is in out/*.json (checked {len(numbers)}; missing {missing})")
sys.exit(1 if fails else 0)
