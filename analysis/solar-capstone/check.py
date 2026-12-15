"""Checks that the finished-analysis numbers on the page match out/results.json. Run: python -I check.py"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
r = json.loads((HERE / "out" / "results.json").read_text(encoding="utf-8"))
page = (HERE.parents[1] / "src" / "content" / "work" / "solar-yield-forecast.md").read_text(encoding="utf-8")
rows = {
    "Simple physical estimate": r["same_time"]["physical"],
    "Linear regression |": r["same_time"]["linear"],
    "Boosted trees | 15": r["same_time"]["boosted_trees"],
    "Same as the last hour": r["next_hour"]["last_hour"],
    "Last hour, adjusted": r["next_hour"]["last_hour_adjusted"],
    "Boosted trees | 9": r["next_hour"]["model"],
    "Same hour yesterday": r["next_day"]["same_hour_yesterday"],
    "Average of the past week": r["next_day"]["same_hour_week_mean"],
    "Boosted trees | 16": r["next_day"]["model"],
}
fails = []
for name, s in rows.items():
    want = f"{s['rmse_pct']:.1f}% | {s['r2']:.2f} |"
    line = next((l for l in page.splitlines() if l.startswith("| " + name)), "")
    print(("PASS " if line.endswith(want) else "FAIL ") + f"{name}: {want}")
    fails += [] if line.endswith(want) else [name]
for text in (f"{r['removed_as_impossible']['ambient_temperature_impossible_2019']:,} air temperatures",
             f"by only about {r['same_time']['linear']['skill_pct']:.0f}%",
             f"by {r['next_hour']['model']['skill_pct']:.0f}%",
             f"only {r['next_day']['model']['skill_pct']:.0f}% better"):
    print(("PASS " if text in page else "FAIL ") + text)
    fails += [] if text in page else [text]
sys.exit(1 if fails else 0)
