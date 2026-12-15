"""Checks for the margins section. Run after fetch.py and build.py."""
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
data = check.out["ratios"]
for key, company in data.items():
    facts = json.loads((HERE / "raw" / f"{key}.json").read_text(encoding="utf-8"))["facts"]["ifrs-full"]
    traced = all(any(f["accn"] == r[m]["accn"] and f["val"] == r[m]["value"] and f["end"] == f"{r['year']}-12-31"
                     for f in facts[tag]["units"][company["unit"]])
                 for r in company["rows"] for m, (_, tag) in build.MEASURES.items())
    check(traced, f"{company['name']}: every figure traces to a filed fact")
    check([r["year"] for r in company["rows"]] == list(build.YEARS), f"{company['name']}: no year is missing")
ericsson = json.loads((HERE.parent / "ericsson-due-diligence" / "out" / "financials.json").read_text(encoding="utf-8"))
same = {r["fiscal_year"]: r["net_sales"]["sek"] for r in ericsson["rows"]}
check(all(same[r["year"]] == r["revenue"] for r in data["ericsson"]["rows"]), "revenue equals the revenue shown on the page")
check.done()
