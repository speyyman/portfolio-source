"""Figure 8. Run after fetch.py: python -I build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import afghan_kit as k
import opium

RAW, OUT = HERE / "raw", HERE / "out"

opium.main(RAW, OUT)
o = k.read_json(OUT / "opium.json")
shapes = k.read_json(OUT / "outlines.json")["provinces"]
k.write_json(OUT, "fig8.json", {
    "years": o["years"], "national": o["national"], "interval": o["interval_2026"], "centres": o["centre_by_year"],
    "provinces": [{"name": p["province"], "hectares": p["hectares"], "rings": shapes[p["province"]]["rings"]} for p in o["provinces"]]})
