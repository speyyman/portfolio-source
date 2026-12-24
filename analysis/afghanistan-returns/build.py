"""Figure 7. Run after fetch.py: python -I build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import afghan_kit as k
import returns

RAW, OUT = HERE / "raw", HERE / "out"

returns.main(RAW, OUT)
r = k.read_json(OUT / "returns.json")
k.write_json(OUT, "fig7.json", {
    "borders": r["border_2026"]["countries"], "monthly": [m for m in r["assisted_monthly"]], "policy": r["policy_dates"],
    "two": r["pakistan_2026_two_counts"]})
