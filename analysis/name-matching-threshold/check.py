"""Checks for the threshold table. Run after build.py."""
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
s = build.analyse()
check(s == check.out["summary"], "results recompute from the list")
rows = s["rows"]
check([r["found"] for r in rows] == sorted(r["found"] for r in rows), "a looser threshold never finds fewer")
base = json.loads((HERE.parent / "name-matching" / "out" / "summary.json").read_text(encoding="utf-8"))
check(next(r for r in rows if r["threshold"] == 85)["found"] == base["steps"][-1]["found"], "at 85% the result equals the main test")
check.done()
