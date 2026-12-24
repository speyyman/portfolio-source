"""Figures 5 and 6. Run after fetch.py: python -I build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import afghan_kit as k
import economy

RAW, OUT = HERE / "raw", HERE / "out"

economy.main(RAW, OUT)
e = k.read_json(OUT / "economy.json")
p = k.read_json(OUT / "prices.json")
k.write_json(OUT, "fig5.json", {
    "output": e["output_index"], "outputUsd": e["output_musd"],
    "indicators": {"index": e["per_person"]["bank_indicators"]["index"], "usd": e["per_person"]["bank_indicators"]["usd"]},
    "update": {"index": e["per_person"]["bank_update"]["index"], "usd": e["per_person"]["bank_update"]["usd"]},
    "ocha": e["per_person"]["ocha"]})
months = list(p["items"]["Wheat"]["months"])
k.write_json(OUT, "fig6.json", {"months": months, "items": [
    {"label": i["label"], "shocks": i["shocks"], "all": [i["months"].get(m) for m in months],
     "near": [i["near_pakistan"]["months"].get(m) for m in months], "far": [i["far_from_pakistan"]["months"].get(m) for m in months],
     "nearGaps": i["near_pakistan"]["gaps"], "farGaps": i["far_from_pakistan"]["gaps"]} for i in p["items"].values()]})
