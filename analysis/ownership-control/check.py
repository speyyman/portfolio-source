"""Checks for the positive control. Run after fetch.py and build.py."""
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
s = build.analyse()
check(s == check.out["summary"], "results recompute from the raw files")
check(all(sum(s[w][level] for level in build.LEVELS) == s["tested"] for w in ("legal_name", "all_names")), "each company is counted once")
check(s["all_names"]["exact"] >= s["legal_name"]["exact"], "more names never find fewer")
check.done()
