"""Figures 1 and 2. Run after fetch.py: python -I build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import afghan_kit as k
import conflict

RAW, OUT = HERE / "raw", HERE / "out"

conflict.main(RAW, OUT)
c = k.read_json(OUT / "conflict.json")
r = k.read_json(OUT / "revisions.json")
k.write_json(OUT, "fig1.json", {
    "months": [m["month"] for m in c["monthly"]], **{f: [m[f] for m in c["monthly"]] for f in ("best", "low", "high")},
    "preliminaryFrom": "2026-01", "found": c["search"]["best"],
    "fits": [{"month": s["break"], "ratio": s["level_ratio"], "lo": s["level_low"], "hi": s["level_high"], "deviance": s["deviance"],
              "fitted": [round(v) for v in s["fitted"]]} for s in c["slider"]],
    "yearly": c["yearly"]})
cells = {}
for e in r["events"]:
    cell = cells.setdefault((e["month"], e["type"]), {"month": e["month"], "type": e["type"], "first": 0, "final": 0})
    cell["first"] += e["first"] or 0
    cell["final"] += e["final"] or 0
k.write_json(OUT, "fig2.json", {"cells": [cells[key] for key in sorted(cells)], "total": r["total"]})
