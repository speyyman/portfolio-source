"""listnet: a ranking for review. Standard library only. Run with `python -I review.py ...`

    python -I review.py --from us --to eu --cutoff 2025-07-01 [--k 20] [--format table|json|csv|html] [--out FILE]

It ranks organisations on the US list that list B (the UK or the EU) had not yet listed at the cutoff, using
graph features computed only from data dated before the cutoff (features.at_cutoff) and the model in model.py.
Every output starts with the backtest for the pair, read from out/final.json, and carries the fixed note.
If the backtest says the model lost to the best simple rule for the pair, the list is ordered by that rule and
one line says so.

It never loads people, vessels or aircraft, never ranks an organisation that is not on the US list, and never
writes a name: rows hold OFAC IDs, scores, feature values and dates only.

Which pairs work: out/edges.json carries US-listed organisations with the earliest UK and EU designation date
of each, so us->uk and us->eu work. The other four ordered pairs would need the UK or EU entries and their links,
which the file does not hold, so they are refused with a message and nothing is run.

Files the tool reads (build.py writes them later; tests/helpers.py writes test and placeholder versions):
  out/model.json  {"format":1, "placeholder":bool, "seed":int, "protocol_hash":str|null,
                   "pairs": {"us-eu": {"model": Block, "attributes": Block}, "us-uk": {...}}}
                  Block = what model.fit returns: names, intercept, coef, mean, scale, penalty, iterations, seed.
  out/final.json  {"format":1, "placeholder":bool, "protocol_hash":str|null,
                   "pairs": {"us-eu": {"verdict": "beat"|"did_not_beat"|"too_few_positives", "best_rule": "recency"|"batch"|"link"|"attributes",
                             "positives":int, "candidates":int, "base_rate":float, "windows":[[from, to], ...],
                             "precision_at": {"25": {"model": {"value","lo","hi"}, "rule": {"value","lo","hi"}, "random": float}, "50": ..., "100": ...}}}}
If neither file exists the tool stops (exit 3). If they exist and lack the pair, or the entry is incomplete, it stops.

Exit codes: 0 done, 2 bad arguments or unsupported pair, 3 input file missing, unreadable or incomplete."""
import argparse
import datetime as dt
import hashlib
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import features  # noqa: E402
import model  # noqa: E402
import report  # noqa: E402

NOTE = report.NOTE
DEFAULT_MODEL = HERE / "out" / "model.json"
DEFAULT_FINAL = HERE / "out" / "final.json"
VERDICTS = ("beat", "did_not_beat", "too_few_positives", "no_backtest")
MIN_POSITIVES = 20


class Fail(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code, self.message = code, message


# ---------------------------------------------------------------- inputs

def read_json(path, what):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise Fail(3, "%s not found: %s" % (what, path))
    except (OSError, ValueError) as e:
        raise Fail(3, "%s could not be read (%s): %s" % (what, e.__class__.__name__, path))


def pair_check(a, b):
    if a == b:
        raise Fail(2, "--from and --to must differ.")
    if a == "eu":
        raise Fail(2, "--from eu: the EU list publishes no links between organisations, so a run would use addresses, "
                      "action dates and GLEIF only. The committed graph file holds US-listed organisations only and "
                      "has no EU entries, so this direction is not available. Nothing was run.")
    if a == "uk":
        raise Fail(2, "--from uk: the UK list publishes ParentCompany and Subsidiary fields, but the committed graph "
                      "file holds US-listed organisations only and has no UK entries or links, so this direction is "
                      "not available. Nothing was run.")
    if b == "us":
        raise Fail(2, "--to us: the committed graph file has no later US listing dates for UK or EU entries, so this "
                      "direction is not available. Nothing was run.")


def load_inputs(args):
    """-> (model json, final json). Real files that exist but lack the pair fail loudly."""
    explicit = args.model is not None or args.final is not None
    mpath, fpath = Path(args.model or DEFAULT_MODEL), Path(args.final or DEFAULT_FINAL)
    if not explicit and not mpath.exists() and not fpath.exists():
        raise Fail(3, "No backtest files: %s and %s do not exist yet (build.py writes them). A ranking is never printed "
                      "without its backtest block. For a trial run pass --model and --final with the placeholder files "
                      "written by tests/helpers.py." % (mpath, fpath))
    m, f = read_json(mpath, "model file"), read_json(fpath, "backtest file")
    if m.get("protocol_hash") and f.get("protocol_hash") and m["protocol_hash"] != f["protocol_hash"]:
        raise Fail(3, "model file and backtest file come from different protocols (protocol_hash differs).")
    return m, f


def build_backtest(pair, m, f):
    """The block every output starts with, from out/final.json. Raises Fail if the pair is missing or incomplete."""
    fp = (f.get("pairs") or {}).get(pair)
    if fp is None:
        raise Fail(3, "the backtest file has no entry for pair %s, so no ranking is printed for it." % pair)
    placeholder = bool(f.get("placeholder") or m.get("placeholder"))
    verdict = "no_backtest" if placeholder else fp.get("verdict")
    if verdict not in VERDICTS:
        raise Fail(3, "the backtest entry for %s has no usable verdict (%r)." % (pair, verdict))
    bt = {"pair": pair, "label": "no backtest yet" if placeholder else "backtest", "placeholder": placeholder, "verdict": verdict,
          "best_rule": fp.get("best_rule"), "positives": fp.get("positives"), "candidates": fp.get("candidates"),
          "base_rate": fp.get("base_rate"), "windows": fp.get("windows"), "precision_at": fp.get("precision_at") or {}}
    if not placeholder:
        for key in ("positives", "candidates"):
            if not isinstance(fp.get(key), int):
                raise Fail(3, "the backtest entry for %s lacks %r." % (pair, key))
        if not bt["precision_at"]:
            raise Fail(3, "the backtest entry for %s lacks precision_at." % pair)
        if verdict == "did_not_beat" and bt["best_rule"] not in model.RULES:
            raise Fail(3, "the backtest entry for %s says the model lost but names no simple rule." % pair)
    text = {"beat": "The model beat the best simple rule (%s) on the held-out windows." % bt["best_rule"],
            "did_not_beat": "The model did NOT beat the best simple rule (%s). A request for the model is ordered by that rule." % bt["best_rule"],
            "too_few_positives": "Fewer than %d later listings (%s). No verdict." % (MIN_POSITIVES, bt["positives"]),
            "no_backtest": "No backtest yet. This ordering only shows the format. It is not evidence of anything."}
    bt["verdict_text"] = text[verdict]
    return bt


def spec_for(pair, m, bt):
    block = (m.get("pairs") or {}).get(pair)
    if block is None:
        raise Fail(3, "the model file has no entry for pair %s." % pair)
    for key in ("model", "attributes"):
        b = block.get(key)
        if b is not None and not all(k in b for k in ("names", "intercept", "coef", "mean", "scale")):
            raise Fail(3, "the %s block for %s is incomplete." % (key, pair))
        if b is not None and not set(b["names"]) <= set(features.FEATURES):
            raise Fail(3, "the %s block for %s names a feature the code does not compute." % (key, pair))
    return {"model": block.get("model"), "attributes": block.get("attributes"), "best_rule": bt["best_rule"], "verdict": bt["verdict"]}


# ---------------------------------------------------------------- the graph for one pair

def pair_graph(g, to):
    """Copy of the graph in which only list `to` counts as the other list, so seeds and candidates use it alone."""
    drop = "uk_date" if to == "eu" else "eu_date"
    out = dict(g)
    out["nodes"] = [dict(n, **{drop: None}) for n in g["nodes"]]
    return out


def table_for(g, to, cutoff):
    """features.at_cutoff on the pair graph. The pair graph goes through a temp file named by its content hash,
    so the cache inside features.py can never mix two graphs."""
    pg = pair_graph(g, to)
    blob = json.dumps(pg, sort_keys=True, separators=(",", ":")).encode("utf-8")
    name = "edges-%s-%s.json" % (to, hashlib.sha256(blob).hexdigest()[:12])
    with tempfile.TemporaryDirectory(prefix="listnet-") as tmp:
        p = Path(tmp) / name
        p.write_bytes(blob)
        return pg, features.at_cutoff(cutoff, path=str(p))


def latest_date(g):
    return max((d for n in g["nodes"] for d in (n["us_date"], n["uk_date"], n["eu_date"]) if d), default=None)


# ---------------------------------------------------------------- one run

def build_result(args, g=None, m=None, f=None):
    a, b, cutoff = args.frm, args.to, args.cutoff
    pair_check(a, b)
    try:
        dt.date.fromisoformat(cutoff)
    except ValueError:
        raise Fail(2, "--cutoff must be an ISO date such as 2025-07-01.")
    if args.k < 1:
        raise Fail(2, "--k must be at least 1.")
    pair = "%s-%s" % (a, b)
    if g is None:
        g = read_json(args.edges, "graph file")
    if m is None:
        m, f = load_inputs(args)
    bt = build_backtest(pair, m, f)
    spec = spec_for(pair, m, bt)
    if args.method == "attributes" and not spec["attributes"]:
        raise Fail(3, "no attributes block for %s in the model file." % pair)
    if args.method == "model" and bt["verdict"] != "did_not_beat" and not spec["model"]:
        raise Fail(3, "no model block for %s in the model file." % pair)
    pg, table = table_for(g, b, cutoff)
    seed = args.seed if args.seed is not None else (m.get("seed") or model.DEFAULT_SEED)
    n_cand = len(table["candidates"])
    want = n_cand if args.explain else args.k
    drivers_fn = model.make_drivers_fn(pg, cutoff, table)
    try:
        ranked = model.rank(table, spec, args.method, k=want, drivers_fn=None if args.explain else drivers_fn, seed=seed)
    except model.ModelError as e:
        raise Fail(3, str(e))
    rows = ranked["rows"]
    if args.explain:
        rows = [r for r in rows if r["id"] == args.explain]
        if not rows:
            raise Fail(2, "entry %s is not a candidate at %s for this pair." % (args.explain, cutoff))
        rows[0]["drivers"] = drivers_fn(rows[0]["id"])
    to_field = b + "_date"
    to_dates = {n["ofac_id"]: n[to_field] for n in pg["nodes"] if n["listed_us"]}
    end, last = model.add_months(cutoff, model.LABEL_MONTHS), latest_date(g)
    available = bool(last and end <= last)
    flags = model.later_flags([r["id"] for r in rows], to_dates, cutoff) if available else {}
    for r in rows:
        r["later"] = flags[r["id"]] if available else None
    hits = sum(1 for r in rows if r["later"])
    labels = {"available": available, "months": model.LABEL_MONTHS, "window_end": end, "latest_date_in_graph": last,
              "hits": hits if available else None, "precision": (hits / len(rows)) if available and rows else None}
    inputs = ("Inputs: links between organisations stated by the US list, shared addresses, US action dates and GLEIF parent "
              "records, all dated before the cutoff. Organisations only. %d organisations already on list %s before the cutoff."
              % (len(table["seeds"]), b.upper()))
    res = {"tool": "listnet", "from": a, "to": b, "cutoff": cutoff, "k": args.k, "backtest": bt,
           "method_requested": ranked["method_requested"], "method_used": ranked["method_used"],
           "method_line": ranked["method_line"], "inputs_line": inputs,
           "counts": {"candidates": n_cand, "seeds": len(table["seeds"]), "present_listed": table["counts"]["present_listed"]},
           "labels": labels, "rows": rows}
    if not n_cand:
        res["empty_message"] = ("No organisation on the US list qualifies at %s: either none was listed in the US before that "
                                "date, or all of them were already on list %s." % (cutoff, b.upper()))
    return res


def render(res, fmt):
    if fmt == "json":
        return report.to_json(res)
    if fmt == "csv":
        return report.to_csv(res, features.FEATURES)
    if fmt == "html":
        return report.to_html(res)
    return report.to_table(res)


def parser():
    p = argparse.ArgumentParser(prog="review.py", description="listnet: a ranking for review. " + NOTE)
    p.add_argument("--from", dest="frm", default="us", choices=["us", "uk", "eu"], help="list A, the list that is ranked (default us)")
    p.add_argument("--to", default="eu", choices=["us", "uk", "eu"], help="list B, the list whose later listings are the labels (default eu)")
    p.add_argument("--cutoff", required=True, help="ISO date. Only data before it is used.")
    p.add_argument("--k", "--top", dest="k", type=int, default=20, help="rows to show (default 20)")
    p.add_argument("--format", default="table", choices=["table", "json", "csv", "html"])
    p.add_argument("--out", help="write to this file instead of the screen")
    p.add_argument("--edges", default=str(features.graph.EDGES), help="graph file (default out/edges.json)")
    p.add_argument("--model", help="model file (default out/model.json)")
    p.add_argument("--final", help="backtest file (default out/final.json)")
    p.add_argument("--method", default="model", choices=list(model.METHODS), help="ordering to use (default model)")
    p.add_argument("--seed", type=int, help="seed for --method random")
    p.add_argument("--explain", help="show one candidate (OFAC entry ID) in full")
    return p


def run(argv):
    """-> (exit code, text for the screen or file, message for stderr)."""
    try:
        args = parser().parse_args(argv)
    except SystemExit as e:
        return int(e.code or 0), "", ""
    try:
        return 0, render(build_result(args), args.format), ""
    except Fail as e:
        return e.code, "", "listnet: " + e.message + "\n"


def main(argv=None):
    args = parser().parse_args(argv)
    code, text, err = run(argv if argv is not None else sys.argv[1:])
    if err:
        sys.stderr.write(err)
    if code == 0:
        data = text.encode("utf-8")
        if args.out:
            Path(args.out).write_bytes(data)
            sys.stderr.write("wrote %s (%d bytes)\n" % (args.out, len(data)))
        else:
            sys.stdout.flush()
            sys.stdout.buffer.write(data)
            sys.stdout.buffer.flush()
    return code


if __name__ == "__main__":
    sys.exit(main())
