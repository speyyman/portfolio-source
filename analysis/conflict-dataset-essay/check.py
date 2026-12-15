"""Reviewer checks for the precision plate, which now sits on the Sudan conflict page (plate 6).
Exit code 0 when all pass. Run after build.py. The page's own numbers are checked by analysis/sudan-conflict/check.py."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
failures = []


def check(ok, label):
    print(("PASS " if ok else "FAIL ") + label)
    if not ok:
        failures.append(label)


def main():
    p = json.loads((HERE.parent / "sudan-conflict" / "out" / "precision.json").read_text(encoding="utf-8"))
    check(p["where_prec_4_or_more"] <= p["events_since_war_start"] and p["date_prec_3_or_more"] <= p["events_since_war_start"],
          "coarse counts do not exceed the events")
    check(round(100 * p["where_prec_4_or_more"] / p["events_since_war_start"], 1) == p["where_prec_4_or_more_percent"]
          and round(100 * p["date_prec_3_or_more"] / p["events_since_war_start"], 1) == p["date_prec_3_or_more_percent"],
          "the shares match the counts")
    for name in ("plate-1.svg", "plate-1-narrow.svg"):
        body = (HERE / "out" / name).read_text(encoding="utf-8")
        check(str(p["where_prec_4_or_more"]) in body and str(p["date_prec_3_or_more"]) in body, f"{name} prints both coarse counts")
        check(body == (HERE.parents[1] / "public" / "work" / "conflict-dataset-essay" / name).read_text(encoding="utf-8"),
              f"{name} in public/ is the one in out/")
    md = (HERE.parents[1] / "src" / "content" / "work" / "sudan-conflict.md").read_text(encoding="utf-8")
    check("/work/conflict-dataset-essay/plate-1.svg" in md, "the Sudan page draws this plate")

    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
