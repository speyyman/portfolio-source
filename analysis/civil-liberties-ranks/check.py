"""Checks for the rank ranges. Run after ../civil-liberties and build.py."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import plate_kit  # noqa: E402
import build  # noqa: E402

check = plate_kit.Checks(HERE)
data = build.ranks()
check(data == check.out["ranks"] and build.summary(data) == check.out["summary"], "ranges recompute from the extracted values")
check(all(r["best"] <= r["rank"] <= r["worst"] for r in data), "every country's place lies inside its range")
check.done()
