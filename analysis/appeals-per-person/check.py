"""Checks for the per-person comparison (plate 5 of the Sudan appeal funding page). Run after fetch.py and build.py."""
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
data, left_out = build.rows()
check(data == check.out["plans"] and left_out == check.out["left_out"], "figures recompute from the raw files")
check(all(r["funded_per_need"] == round(r["funded"] / r["in_need"], 1) for r in data), "money per person is money over people")
sudan = check.out["summary"]["sudan"]
flows = json.loads((HERE.parent / "sudan-funding" / "out" / "summary.json").read_text(encoding="utf-8")) if (HERE.parent / "sudan-funding" / "out" / "summary.json").exists() else None
check(round(sudan["funded"] / 1e9, 2) == 1.66 and round(sudan["asked"] / 1e9, 2) == 4.16, "Sudan matches the figures on the Sudan funding page")
# The appeals comparison is now the section "Sudan beside other appeals" of the funding page.
check.page(HERE.parents[1] / "src" / "content" / "work" / "sudan-conflict.md", only="funding", extra=(10, 46, 36, 200),
           also=("sudan-funding", "sudan-funding-flows"))
check.done()
