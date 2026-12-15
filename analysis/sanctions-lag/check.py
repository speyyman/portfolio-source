"""Checks for the list timing page. Run after fetch.py and build.py."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import plate_kit  # noqa: E402
import build  # noqa: E402

check = plate_kit.Checks(HERE)
check.checksums()
check(build.valid_inn("7702070139") and not build.valid_inn("7702070138") and not build.valid_inn("770207013"),
      "tax number check digit accepts a good number and refuses bad ones")
lists = build.load()
summary, matches = build.analyse(lists)
check(summary == check.out["summary"] and matches == check.out["matches"], "results recompute from the raw lists")
check(all(i in lists[key] and m["inn"] in lists[key][i]["inns"] for m in matches for key in ("us", "uk", "eu") if key in m for i in m[key]),
      "every matched pair traces to a record holding that tax number")
check(all(p["names_agree_percent"] >= 70 for p in summary["pairs"].values()), "most matched pairs also share a spelled name")
check(all(len(m["inn"]) == 10 for m in matches), "only organisation tax numbers are used")
t = summary["totals"]
combos = summary["combinations"]
check(t["us_not_on_eu"] == combos["us"] + combos["us+uk"] and t["us_not_on_uk"] == combos["us"] + combos["us+eu"],
      "US-listed organisations missing from the EU and UK lists are counted from the combinations")
check(all(p["shared"] == p["second_later"] + p["first_later"] + p["same_day"] for p in summary["pairs"].values()),
      "later, earlier and same-day listings add up to the organisations on both lists")
check.page(HERE.parents[1] / "src" / "content" / "work" / "sanctions-lag.md", extra=(17, 100),  # about 17 months is 525 days, and "per 100 right ones" is the unit of the threshold table
           also=("name-matching", "name-matching-threshold", "ownership-control", "sanctions-years"))
check.done()
