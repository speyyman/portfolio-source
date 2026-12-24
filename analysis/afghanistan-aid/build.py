"""Figures 3 and 4. Run after fetch.py: python -I build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import afghan_kit as k
import aid

RAW, OUT = HERE / "raw", HERE / "out"

aid.main(RAW, OUT)
a = k.read_json(OUT / "aid.json")
h = k.read_json(OUT / "hunger.json")
own = next(p["usd"] for p in a["plan_2026_by_money_year"] if p["money_year"] == "2026")
k.write_json(OUT, "fig3.json", {
    "years": [{f: y[f] for f in ("year", "asked", "recorded", "in_need", "per_person", "funded_percent", "us_share")} for y in a["years"]],
    "sameYear2026": own, "other2026": a["range_2026"]["other_usd"]})
k.write_json(OUT, "fig4.json", {"winters": h["winters"], "bridge": h["bridge"]})
