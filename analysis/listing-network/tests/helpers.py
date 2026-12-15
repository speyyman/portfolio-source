"""Test helpers for listnet. Standard library only.

* fixture_files(dir): writes a hand-made model file and backtest file for the made-up graph in fixture.json.
  Pair us-eu says the model beat the best rule. Pair us-uk says the model lost to the recency rule.
* placeholder_files(dir, edges): fits a quick model on the committed graph so review.py can run before the real
  out/model.json and out/final.json exist. Both files are marked "placeholder": true, and review.py then prints
  'no backtest yet'. Never write them into out/. This function refuses to.

Command line: python -I tests/helpers.py OUTDIR [EDGES]   (writes OUTDIR/model.json and OUTDIR/final.json)"""
import json
import sys
from pathlib import Path

TESTS = Path(__file__).resolve().parent
ROOT = TESTS.parent
sys.path.insert(0, str(ROOT))
import features  # noqa: E402
import model  # noqa: E402
import review  # noqa: E402

FIXTURE = TESTS / "fixture.json"
PAIRS = ("us-eu", "us-uk")


def dump(path, obj):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def fixture_files(outdir):
    out = Path(outdir)
    names = ["days_since_us", "batch_mate", "seed_nbrs_1", "degree"]
    block = {"names": names, "intercept": -1.0, "coef": [-0.4, 0.9, 1.1, 0.3], "mean": [400.0, 0.3, 0.2, 0.5],
             "scale": [300.0, 0.45, 0.4, 0.8], "penalty": 1.0, "iterations": 300, "seed": 1}
    attr = {"names": ["days_since_us", "batch_mate"], "intercept": -1.0, "coef": [-0.4, 0.9], "mean": [400.0, 0.3],
            "scale": [300.0, 0.45], "penalty": 1.0, "iterations": 300, "seed": 1}
    m = {"format": 1, "placeholder": False, "fixture": True, "seed": 7, "protocol_hash": "fixture",
         "pairs": {p: {"model": block, "attributes": attr} for p in PAIRS}}
    cell = lambda v, lo, hi: {"value": v, "lo": lo, "hi": hi}
    pa = lambda: {"25": {"model": cell(0.30, 0.15, 0.45), "rule": cell(0.20, 0.08, 0.35), "random": 0.014},
                  "50": {"model": cell(0.24, 0.12, 0.36), "rule": cell(0.18, 0.08, 0.30), "random": 0.014}}
    f = {"format": 1, "placeholder": False, "fixture": True, "protocol_hash": "fixture", "pairs": {
        "us-eu": {"verdict": "beat", "best_rule": "batch", "positives": 77, "candidates": 5668, "base_rate": 0.0136,
                  "windows": [["2025-07-01", "2026-01-01"], ["2026-01-01", "2026-07-01"]], "precision_at": pa()},
        "us-uk": {"verdict": "did_not_beat", "best_rule": "recency", "positives": 61, "candidates": 5668, "base_rate": 0.0108,
                  "windows": [["2025-07-01", "2026-01-01"], ["2026-01-01", "2026-07-01"]], "precision_at": pa()}}}
    dump(out / "model.json", m)
    dump(out / "final.json", f)
    return out / "model.json", out / "final.json"


def placeholder_files(outdir, edges=None, cutoff="2024-01-01"):
    out = Path(outdir).resolve()
    if out == (ROOT / "out").resolve():
        raise SystemExit("refusing to write placeholder files into out/")
    g = json.loads(Path(edges or features.graph.EDGES).read_text(encoding="utf-8"))
    pairs, fpairs = {}, {}
    for to in ("eu", "uk"):
        pg, table = review.table_for(g, to, cutoff)
        dates = {n["ofac_id"]: n[to + "_date"] for n in pg["nodes"] if n["listed_us"]}
        ids = table["candidates"]
        y = model.later_flags(ids, dates, cutoff)
        names = list(features.FEATURES)
        blk = model.fit(table["features"], ids, {i: int(y[i]) for i in ids}, names)
        attr = model.fit(table["features"], ids, {i: int(y[i]) for i in ids}, model.NON_GRAPH)
        pairs["us-" + to] = {"model": blk, "attributes": attr}
        fpairs["us-" + to] = {"verdict": "no_backtest", "best_rule": None, "positives": sum(y.values()), "candidates": len(ids),
                              "precision_at": {}}
    dump(out / "model.json", {"format": 1, "placeholder": True, "seed": model.DEFAULT_SEED, "protocol_hash": None,
                              "note": "Placeholder fitted on one development cutoff by tests/helpers.py. Not a result.", "pairs": pairs})
    dump(out / "final.json", {"format": 1, "placeholder": True, "protocol_hash": None, "pairs": fpairs})
    return out / "model.json", out / "final.json"


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    a, b = placeholder_files(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    print("wrote", a, "and", b)
