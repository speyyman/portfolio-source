"""Figures 9 and 10. Run the conflict and aid builds first. Run after fetch.py: python -I build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import afghan_kit as k
import counts

RAW, OUT = HERE / "raw", HERE / "out"

done = {n: k.read_json(HERE.parent / folder / "out" / f"{n}.json")
        for n, folder in (("conflict", "afghanistan-conflict"), ("revisions", "afghanistan-conflict"), ("aid", "afghanistan-aid"))}
out = counts.build(RAW, done)
k.write_json(OUT, "gender.json", out["gender"])
k.write_json(OUT, "disputes.json", out["disputes"])
g = out["gender"]
k.write_json(OUT, "fig9.json", {"rows": out["disputes"]["rows"]})
k.write_json(OUT, "fig10.json", {"labour": g["labour_force"], "survey": g["survey"], "school": g["school"], "cohort": g["cohort_check"]})
