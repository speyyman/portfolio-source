"""Checks for the by-year section. Run after ../sanctions-lag/fetch.py and build.py."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import plate_kit  # noqa: E402
import build  # noqa: E402

check = plate_kit.Checks(HERE)
s = build.analyse()
check(s == check.out["summary"], "counts recompute from the raw list")
check(sum(s["kinds"].values()) == s["entries"], "every entry has a publication year")
check.done()
