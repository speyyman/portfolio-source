"""Checks for the first-count page. Run after fetch.py and build.py."""
import json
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
world, by = build.compare(*build.load())
check(by == check.out["countries"] and build.summary(world, by) == check.out["summary"], "results recompute from the raw files")
check(all(r["final_deaths"] - r["candidate_deaths"] == r["added_deaths"] - r["dropped_deaths"] + r["kept_change"] for r in [world, *by.values()]),
      "added, dropped and revised add up to the change")
check(sum(r["final_deaths"] for r in by.values()) == world["final_deaths"], "countries add up to the world")
check(by["Sudan"]["final_deaths"] == 75174, "Sudan's final figure matches the Sudan page")
names = check.out["summary"]["large_up_names"]
page = plate_kit.part(HERE.parents[1] / "src" / "content" / "work" / "sudan-conflict.md", "revisions")
check(all(n in page for n in names) and len(names) == check.out["summary"]["large_up"], "the page names every country that rose by more than 25%")
check.page(HERE.parents[1] / "src" / "content" / "work" / "sudan-conflict.md", extra=(32505, 24173, 1000, 25), only="revisions")
check.done()
