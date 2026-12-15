"""Checks for the recipients section. Run after fetch.py and build.py."""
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
rows = build.flows()
check(len({f["id"] for f in rows}) == len(rows), "no flow appears twice")
check(build.analyse(rows) == check.out["summary"], "results recompute from the raw flows")
check(check.out["summary"]["first"]["total"] == json.loads((HERE.parent / "sudan-funding" / "out" / "summary.json").read_text(encoding="utf-8"))["plan_2025"]["funded"],
      "incoming money, without pledges, equals the total on the Sudan funding page")
check(abs(sum(g["percent"] for g in check.out["summary"]["first"]["groups"].values()) - 100) <= 0.3, "shares add to 100")
check.done()
