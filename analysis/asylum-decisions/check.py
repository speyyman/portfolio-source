"""Checks for the asylum decisions page. Run after fetch.py and build.py."""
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
rows = build.load()
low, high = build.wilson(50, 100)
check(abs(low - 0.4038) < 1e-3 and abs(high - 0.5962) < 1e-3, "Wilson interval matches a value worked by hand (50 of 100)")
low, high = build.wilson(1, 10)
check(abs(low - 0.0179) < 1e-3 and abs(high - 0.4042) < 1e-3, "Wilson interval matches a value worked by hand (1 of 10)")
check(check.out["rates"] == build.rates(rows), "rates recompute from the raw pages")
ids = [(r["year"], r["coo_iso"], r["coa_iso"], r["procedure_type"], r["dec_level"], r["dec_pc"]) for r in rows]
check(len(ids) == len(set(ids)), "no decision row appears twice")
check(check.out["other_levels"] == build.other_levels(rows), "decisions at other levels recompute from the raw pages")
germany = check.out["other_levels"]["AFG"]["2025"]["Germany"]
check(germany["RA"]["recognized"] == 29163 and "FI" not in germany, "Germany 2025: Afghans recognised at the repeat/reopened level, none of it in the first-instance rates")
data = check.out["rates"]
check(all(r["decided"] >= build.MINIMUM for c in data.values() for y in c.values() for r in y["countries"].values()),
      "no country below the minimum is shown")
check.page(HERE.parents[1] / "src" / "content" / "work" / "asylum-decisions.md", extra=(95, 100))
check.done()
