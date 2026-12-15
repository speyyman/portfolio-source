"""Checks for the monthly chart. Run after ../sudan-conflict/fetch.py and build.py."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import plate_kit  # noqa: E402
import build  # noqa: E402

check = plate_kit.Checks(HERE)
data = build.months()
check(data == check.out["months"] and build.summary(data) == check.out["summary"], "months recompute from the raw files")
check(not any(v["final"] and v["preliminary"] for v in data.values()), "no month mixes final and preliminary records")
check.done()
