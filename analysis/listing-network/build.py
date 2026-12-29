"""Evaluation of the listing network. Standard library only.

    python -I build.py --stage dev      choose features and penalty on the development cutoffs, write out/protocol.json
                                        and out/dev.json, then stop
    python -I build.py --stage final    run the final windows once with the protocol unchanged, write everything else

Pairs: the committed graph holds US-listed organisations with the earliest UK and EU designation date of each.
So two directions can be tested, us-eu and us-uk. The combined label 'UK or EU' (us-either) is the headline test.
The other four ordered pairs of US, UK and EU are not possible with the data held and nothing is run for them.

Test: at a cutoff, rank US-listed Russian organisations that the other list had not listed yet. The label is a
listing by the other list in the six months after the cutoff, matched by tax number. Features use only data dated
before the cutoff (features.at_cutoff). The statistical model and the simple rules are in model.py.

Development cutoffs: 2023-01-01 to 2025-01-01 every six months. The model is checked by forward chaining on them:
fit on the earlier cutoffs, score the next one. Final windows: cutoff 2025-07-01 to 2026-01-01 and cutoff
2026-01-01 to 2026-07-01, pooled. The final stage refuses to run twice.

Options: --backend python (default) or neo4j. With neo4j the feature tables of the headline label are also built in
the database at every cutoff used and compared with the Python tables (neo4j_backend.parity). The result goes into
out/summary.json only if that comparison ran. The password is read from NEO4J_PASSWORD."""
import argparse
import bisect
import hashlib
import itertools
import json
import math
import os
import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "ownership-screen"))
import plate_kit as k  # noqa: E402
import features  # noqa: E402
import graph  # noqa: E402
import layout  # noqa: E402
import model  # noqa: E402
import report  # noqa: E402
import review  # noqa: E402

PAGE = "listing-network"
OUT = HERE / "out"
DEV = ["2023-01-01", "2023-07-01", "2024-01-01", "2024-07-01", "2025-01-01"]
FINAL = ["2025-07-01", "2026-01-01"]
ALL_CUTOFFS = DEV + FINAL
PAIRS = {"us-eu": "eu", "us-uk": "uk", "us-either": None}
HEADLINE = "us-either"
CLI_PAIRS = ("us-eu", "us-uk")
RULE_NAMES = ["recency", "batch", "link", "attributes"]
METHOD_ORDER = ["random", "recency", "batch", "link", "attributes", "model"]
K_PRIMARY, K_ALSO = 20, [25, 50, 100]
KS = [K_PRIMARY] + K_ALSO
CURVE_KS = [10, 20, 30, 50, 75, 100, 150, 200, 300]
BOOT_N, BOOT_SEED = 10000, 20261215
COEF_BOOT_N = 200
MIN_POSITIVES = 20
TOP = 600
FEATURE_SETS = {
    "all": list(features.FEATURES),
    "core": model.NON_GRAPH + ["degree", "seed_nbrs_1", "seed_nbrs_2", "ppr", "adamic_adar", "addr_shares_seed", "gleif_seed"],
    "lean": model.NON_GRAPH + ["seed_nbrs_1", "ppr", "addr_shares_seed"],
}
PENALTIES = [0.01, 0.1, 1.0]
ITERATIONS = 300
LABELS = {"us-eu": "US to EU", "us-uk": "US to UK", "us-either": "US to UK or EU"}
FEATURE_TEXT = {
    "days_since_us": "days since US listing", "n_programmes": "US programmes", "batch_mate": "same action as a seed",
    "has_lei": "has an LEI", "action_size": "size of its action", "degree": "links",
    "seed_nbrs_1": "seeds 1 link away", "seed_nbrs_2": "seeds 2 links away", "ppr": "personalised PageRank",
    "adamic_adar": "Adamic-Adar to seeds", "addr_shares_seed": "address shared, seed",
    "addr_shares_any": "address shared, any", "gleif_seed": "GLEIF parent is seed",
    "wcc_has_seed": "component has seed", "wcc_size": "component size"}


def log(*a):
    print(*a, flush=True)


def dump(path, obj):
    Path(path).write_text(json.dumps(obj, indent=1, sort_keys=False, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


# ---------------------------------------------------------------- tables and labels

def table_for(g, pair, cutoff):
    to = PAIRS[pair]
    if to:
        t = review.table_for(g, to, cutoff)[1]
    else:
        t = features.at_cutoff(cutoff, path=str(graph.EDGES))
    features._cache.clear()
    return t


def to_dates(g, pair):
    """{OFAC id: date the other list(s) listed it, or None}. For us-either the earlier of the UK and EU dates."""
    out = {}
    for n in g["nodes"]:
        if n["listed_us"]:
            ds = [n[f] for f in (("uk_date", "eu_date") if PAIRS[pair] is None else (PAIRS[pair] + "_date",)) if n[f]]
            out[n["ofac_id"]] = min(ds) if ds else None
    return out


def pair_data(g, cutoffs, pairs=PAIRS):
    out = {}
    for pair in pairs:
        td = to_dates(g, pair)
        out[pair] = {}
        for c in cutoffs:
            t = table_for(g, pair, c)
            out[pair][c] = {"table": t, "y": model.later_flags(t["candidates"], td, c)}
    return out


def fit_rows(blocks):
    """blocks: list of (cutoff, {"table", "y"}). -> (feats, ids, labels) with ids like '2023-01-01:6824'."""
    feats, ids, labels = {}, [], {}
    for c, b in blocks:
        for i in b["table"]["candidates"]:
            key = c + ":" + i
            feats[key], labels[key] = b["table"]["features"][i], int(b["y"][i])
            ids.append(key)
    return feats, ids, labels


# ---------------------------------------------------------------- metrics

def auc_from_labels(seq):
    p = sum(seq)
    n = len(seq) - p
    if not p or not n:
        return None
    seen_neg, num = 0, 0
    for y in seq:
        if y:
            num += n - seen_neg
        else:
            seen_neg += 1
    return num / (p * n)


def order_for(method, table, spec):
    return model.order(method, table, spec, seed=model.DEFAULT_SEED)


def block_pack(blocks):
    return [(c, {"table": b["table"], "y": b["y"]}) for c, b in blocks]


# ---------------------------------------------------------------- development stage (forward chaining)

def dev_job(job):
    """One feature set and penalty for one pair. Train on cutoffs before t, score cutoff t, for t = 1 to 4."""
    pair, kind, setname, penalty, packs = job
    names = FEATURE_SETS[setname] if kind == "model" else model.NON_GRAPH
    res = []
    for t in range(1, len(packs)):
        feats, ids, labels = fit_rows(packs[:t])
        block = model.fit(feats, ids, labels, names, penalty=penalty, iterations=ITERATIONS)
        c, b = packs[t]
        tab = b["table"]
        sc = {i: model.score_one(block, tab["features"][i])[1] for i in tab["candidates"]}
        order = sorted(tab["candidates"], key=lambda i: (-sc[i], int(i)))
        seq = [int(b["y"][i]) for i in order]
        res.append({"cutoff": c, "p20": sum(seq[:K_PRIMARY]) / K_PRIMARY, "auc": auc_from_labels(seq)})
    return {"pair": pair, "kind": kind, "set": setname, "penalty": penalty, "tests": res}


def rule_eval(pd_pair, test_cutoffs):
    """Simple rules (not fitted) at each cutoff: precision at 20 and AUC. Random is its expected value."""
    out = {m: [] for m in ("random", "recency", "batch", "link")}
    for c in test_cutoffs:
        b = pd_pair[c]
        n, pos = len(b["table"]["candidates"]), sum(b["y"].values())
        out["random"].append({"cutoff": c, "p20": pos / n if n else None, "auc": 0.5})
        for m in ("recency", "batch", "link"):
            seq = [int(b["y"][i]) for i in order_for(m, b["table"], {})]
            out[m].append({"cutoff": c, "p20": sum(seq[:K_PRIMARY]) / K_PRIMARY, "auc": auc_from_labels(seq)})
    return out


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def stage_dev():
    if (OUT / "protocol.json").exists():
        sys.exit("out/protocol.json already exists. The development stage is finished. Delete it only to start the protocol again.")
    g = graph.load()
    log("tables for the development cutoffs")
    pd = pair_data(g, DEV)
    jobs = []
    for pair in PAIRS:
        packs = block_pack([(c, pd[pair][c]) for c in DEV])
        for s in FEATURE_SETS:
            for p in PENALTIES:
                jobs.append((pair, "model", s, p, packs))
        for p in PENALTIES:
            jobs.append((pair, "attributes", "attributes", p, packs))
    log("fitting %d configurations on %d workers" % (len(jobs), min(16, os.cpu_count() or 1)))
    with ProcessPoolExecutor(max_workers=min(16, os.cpu_count() or 1)) as ex:
        results = list(ex.map(dev_job, jobs))
    tests = DEV[1:]
    configs = {}
    for r in results:
        key = (r["kind"], r["set"], r["penalty"])
        configs.setdefault(key, {})[r["pair"]] = r["tests"]
    table = []
    for (kind, setname, pen), by_pair in configs.items():
        p20 = mean([t["p20"] for tl in by_pair.values() for t in tl])
        auc = mean([t["auc"] for tl in by_pair.values() for t in tl])
        table.append({"kind": kind, "set": setname, "penalty": pen, "mean_p20": p20, "mean_auc": auc,
                      "by_pair": {p: {"mean_p20": mean([t["p20"] for t in tl]), "mean_auc": mean([t["auc"] for t in tl]),
                                      "tests": tl} for p, tl in by_pair.items()}})
    pick = lambda kind: max((c for c in table if c["kind"] == kind), key=lambda c: (round(c["mean_p20"], 12), round(c["mean_auc"], 12), c["penalty"]))
    best_m, best_a = pick("model"), pick("attributes")
    rules = {p: rule_eval(pd[p], tests) for p in PAIRS}
    summary, best_rule = {}, {}
    for pair in PAIRS:
        att = best_a["by_pair"][pair]["tests"]
        mod = best_m["by_pair"][pair]["tests"]
        per = {m: rules[pair][m] for m in rules[pair]}
        per["attributes"], per["model"] = att, mod
        summary[pair] = {m: {"tests": per[m], "mean_p20": mean([t["p20"] for t in per[m]]), "mean_auc": mean([t["auc"] for t in per[m]])}
                         for m in METHOD_ORDER}
        best_rule[pair] = max(RULE_NAMES, key=lambda m: (round(summary[pair][m]["mean_p20"], 12), round(summary[pair][m]["mean_auc"], 12), -RULE_NAMES.index(m)))
    counts = {p: [{"cutoff": c, "candidates": len(pd[p][c]["table"]["candidates"]), "seeds": len(pd[p][c]["table"]["seeds"]),
                   "positives": sum(pd[p][c]["y"].values())} for c in DEV] for p in PAIRS}
    edges_hash = hashlib.sha256(graph.EDGES.read_bytes()).hexdigest()
    protocol = {
        "format": 1,
        "purpose": "Fixed before any final window was run. build.py --stage final reads it and changes nothing.",
        "pairs": {"tested": list(PAIRS), "headline": HEADLINE, "label_text": LABELS,
                  "not_possible": "UK to US, UK to EU, EU to US, EU to UK: the graph file holds US-listed organisations only and gives no UK or EU entries, links or later US dates. These four directions are not run."},
        "development_cutoffs": DEV,
        "final_windows": [[c, model.add_months(c, model.LABEL_MONTHS)] for c in FINAL],
        "label_months": model.LABEL_MONTHS,
        "candidates": "Russian organisations with a valid tax number, US-listed on or after 2022-02-24 and before the cutoff, not on the other list before the cutoff.",
        "label": "Listed by the other list (UK, EU, or either) in the six months from the cutoff, matched by tax number.",
        "features": {"model": FEATURE_SETS[best_m["set"]], "model_set": best_m["set"], "attributes": model.NON_GRAPH},
        "model": {"kind": "logistic regression", "penalty_type": "L2", "model_penalty": best_m["penalty"], "attributes_penalty": best_a["penalty"],
                  "iterations": ITERATIONS, "seed": model.DEFAULT_SEED,
                  "fit_on": "all candidates at the five development cutoffs, pooled, one fit per pair"},
        "rules": {"B0": "random, expected precision is the base rate", "B1": "recency", "B2": "batch", "B3": "link", "B4": "attributes"},
        "best_rule": best_rule,
        "best_rule_choice": "the highest mean precision at 20 over the four forward-chained development tests, then mean AUC",
        "selection": {"method": "forward chaining on the development cutoffs: fit on earlier cutoffs, score the next one, four tests",
                      "options_tried": {"feature_sets": {s: len(v) for s, v in FEATURE_SETS.items()}, "penalties": PENALTIES},
                      "chosen_by": "highest mean precision at 20 over the three label definitions and four tests, then mean AUC"},
        "primary_metric": {"name": "precision at k", "k": K_PRIMARY, "pooled": "hits in the top k of each final window over 2 k"},
        "second_metric": {"name": "AUC", "pooled": "pairs of one later-listed and one other candidate are compared inside a window, then added over both windows"},
        "also_reported_k": K_ALSO,
        "bootstrap": {"resamples": BOOT_N, "seed": BOOT_SEED,
                      "unit": "candidates, resampled with replacement inside each final window, the two windows kept apart",
                      "paired": "one draw is used for the model and the rule in every difference",
                      "interval": "2.5th and 97.5th percentiles"},
        "success_rule": ("The model beats the best simple rule for a pair only if the paired bootstrap 95% interval of the difference "
                         "in precision at 20 (model minus rule) excludes zero on the high side. If it includes zero or lies below, the verdict is did_not_beat."),
        "minimum_positives": MIN_POSITIVES,
        "too_few_positives": "A pair with fewer than 20 later listings in the final windows is reported with its count and no verdict.",
        "label_sensitivity": "Same orderings with a looser label. A later listing also counts when the other list holds an organisation with the same normalised name and no tax number.",
        "data": {"edges_sha256": edges_hash},
    }
    protocol["protocol_hash"] = hashlib.sha256(json.dumps(protocol, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
    dev = {"format": 1, "cutoffs": DEV, "test_cutoffs": tests, "counts": counts, "selected": {"model": {"set": best_m["set"], "penalty": best_m["penalty"]},
           "attributes": {"penalty": best_a["penalty"]}}, "best_rule": best_rule, "configurations": table, "methods": summary,
           "note": "Rows at a cutoff are scored by a model fitted on earlier cutoffs only. The first cutoff is used for fitting alone."}
    k.write_json(HERE, "dev.json", dev)
    k.write_json(HERE, "protocol.json", protocol)
    log("wrote out/protocol.json and out/dev.json")
    log(json.dumps({"selected": dev["selected"], "best_rule": best_rule, "hash": protocol["protocol_hash"]}, indent=1))
    for pair in PAIRS:
        log(pair, {m: (round(summary[pair][m]["mean_p20"], 3), round(summary[pair][m]["mean_auc"], 3)) for m in METHOD_ORDER})
        log("  counts", [(c["cutoff"], c["candidates"], c["positives"]) for c in counts[pair]])


# ---------------------------------------------------------------- bootstrap

def make_window(table, y, orders, extra_keep=None):
    """Window spec for the bootstrap: n candidates, labels by index, and each method's order as indices."""
    ids = [i for i in table["candidates"] if extra_keep is None or i in extra_keep]
    idx = {i: n for n, i in enumerate(ids)}
    yv = [int(y[i]) for i in ids]
    ordr = {m: [idx[i] for i in o if i in idx] for m, o in orders.items()}
    return {"n": len(ids), "y": yv, "order": ordr,
            "top": {m: o[:TOP] for m, o in ordr.items()},
            "ppos": {m: [p for p, c in enumerate(o[:TOP]) if yv[c]] for m, o in ordr.items()},
            "fpos": {m: [p for p, c in enumerate(o) if yv[c]] for m, o in ordr.items()}}


def prec_hits(w, m, cnt, ks):
    seq = list(map(cnt.get, w["top"][m], itertools.repeat(0)))
    cw = list(itertools.accumulate(seq))
    ypos = w["ppos"][m]
    out = {}
    for kk in ks:
        q = bisect.bisect_left(cw, kk)
        hits = 0
        for p in ypos:
            if p >= q:
                break
            hits += seq[p]
        if q < len(seq) and p_is_pos(w, m, q):
            hits += kk - (cw[q - 1] if q else 0)
        out[kk] = hits
    return out


def p_is_pos(w, m, q):
    return w["y"][w["top"][m][q]] == 1


def auc_parts(w, m, cnt):
    seq = list(map(cnt.get, w["order"][m], itertools.repeat(0)))
    cw = list(itertools.accumulate(seq))
    ppos = w["fpos"][m]
    ptot = sum(seq[p] for p in ppos)
    ntot = cw[-1] - ptot
    if not ptot or not ntot:
        return 0, 0
    num, run = 0, 0
    for p in ppos:
        c = seq[p]
        if c:
            run += c
            num += c * (ntot - (cw[p] - run))
    return num, ptot * ntot


def one_draw(windows, rng, methods, auc_methods, ks, whole=False):
    hits = {m: dict.fromkeys(ks, 0) for m in methods}
    num = dict.fromkeys(auc_methods, 0)
    den = dict.fromkeys(auc_methods, 0)
    for w in windows:
        cnt = {i: 1 for i in range(w["n"])} if whole else Counter(rng.choices(range(w["n"]), k=w["n"]))
        for m in methods:
            for kk, h in prec_hits(w, m, cnt, ks).items():
                hits[m][kk] += h
        for m in auc_methods:
            a, b = auc_parts(w, m, cnt)
            num[m] += a
            den[m] += b
    prec = {m: {kk: hits[m][kk] / (len(windows) * kk) for kk in ks} for m in methods}
    auc = {m: (num[m] / den[m] if den[m] else None) for m in auc_methods}
    return prec, auc


def pct(vals, q):
    vals = sorted(vals)
    return vals[int(round(q * (len(vals) - 1)))]


def bootstrap(windows, methods, auc_methods, ks, best, n=BOOT_N, seed=BOOT_SEED):
    """Point values, 95% intervals, and paired differences model minus the best rule. Same draw for everything."""
    rng = random.Random(seed)
    point_p, point_a = one_draw(windows, rng, methods, auc_methods, ks, whole=True)
    draws_p = {m: {kk: [] for kk in ks} for m in methods}
    draws_d = {kk: [] for kk in ks}
    draws_a = {m: [] for m in auc_methods}
    draws_ad = []
    for _ in range(n):
        p, a = one_draw(windows, rng, methods, auc_methods, ks)
        for m in methods:
            for kk in ks:
                draws_p[m][kk].append(p[m][kk])
        for kk in ks:
            draws_d[kk].append(p["model"][kk] - p[best][kk])
        for m in auc_methods:
            if a[m] is not None:
                draws_a[m].append(a[m])
        if a.get("model") is not None and a.get(best) is not None:
            draws_ad.append(a["model"] - a[best])
    cell = lambda v, xs: {"value": v, "lo": pct(xs, 0.025), "hi": pct(xs, 0.975)} if xs else {"value": v, "lo": None, "hi": None}
    return {
        "precision": {m: {str(kk): cell(point_p[m][kk], draws_p[m][kk]) for kk in ks} for m in methods},
        "difference": {str(kk): cell(point_p["model"][kk] - point_p[best][kk], draws_d[kk]) for kk in ks},
        "auc": {m: cell(point_a[m], draws_a[m]) for m in auc_methods},
        "auc_difference": cell((point_a["model"] - point_a[best]) if point_a.get("model") is not None and point_a.get(best) is not None else None, draws_ad)}


# ---------------------------------------------------------------- label sensitivity (names stay in memory)

def loose_dates():
    """{'uk': {OFAC id: earliest date of a UK entry with no tax number and the same normalised name}, 'eu': {...}}.
    Names are read and compared here and are never written."""
    mod = graph.lag()
    lag_raw = graph.LAG / "raw"
    us = mod.read_us(lag_raw / "us.xml")
    out = {}
    for key, reader, name in (("uk", mod.read_uk, "uk.xml"), ("eu", mod.read_eu, "eu.csv")):
        entries = mod.dated(reader(lag_raw / name))
        by_name = {}
        for e in entries.values():
            if e["inns"]:
                continue
            for nm in e["names"]:
                by_name[nm] = min(by_name.get(nm, e["date"]), e["date"])
        out[key] = {}
        for i, e in us.items():
            ds = [by_name[nm] for nm in e["names"] if nm in by_name]
            if ds:
                out[key][i] = min(ds).isoformat()
    return out


def loose_for(pair, strict, loose):
    keys = ("uk", "eu") if PAIRS[pair] is None else (PAIRS[pair],)
    out = {}
    for i, d in strict.items():
        ds = [x for x in [d] + [loose[kk].get(i) for kk in keys] if x]
        out[i] = min(ds) if ds else None
    return out


# ---------------------------------------------------------------- final stage

def read_protocol():
    p = json.loads((OUT / "protocol.json").read_text(encoding="utf-8"))
    body = {k_: v for k_, v in p.items() if k_ != "protocol_hash"}
    want = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
    if want != p["protocol_hash"]:
        sys.exit("out/protocol.json does not match its hash. Stop.")
    if hashlib.sha256(graph.EDGES.read_bytes()).hexdigest() != p["data"]["edges_sha256"]:
        sys.exit("out/edges.json changed since the protocol was written. Stop.")
    return p


def final_fit_job(job):
    pair, kind, names, penalty, packs = job
    feats, ids, labels = fit_rows(packs)
    return (pair, kind, model.fit(feats, ids, labels, names, penalty=penalty, iterations=ITERATIONS))


def coef_boot_job(job):
    names, penalty, packs, seed = job
    feats, ids, labels = fit_rows(packs)
    rng = random.Random(seed)
    draw = [ids[rng.randrange(len(ids))] for _ in ids]
    # resampled rows get their own keys so that fit() sees one row per draw
    f2, l2, i2 = {}, {}, []
    for n, i in enumerate(draw):
        key = "%d|%s" % (n, i)
        f2[key], l2[key] = feats[i], labels[i]
        i2.append(key)
    b = model.fit(f2, i2, l2, names, penalty=penalty, iterations=ITERATIONS)
    return b["coef"], b["scale"]


def stage_final(backend):
    if (OUT / "final.json").exists():
        sys.exit("out/final.json exists. The final windows run once. Stop.")
    protocol = read_protocol()
    g = graph.load()
    if backend == "neo4j" and not os.environ.get("NEO4J_PASSWORD"):
        log("NEO4J_PASSWORD is not set. Nothing was run.")
        sys.exit(4)
    mnames, anames = protocol["features"]["model"], protocol["features"]["attributes"]
    mpen, apen = protocol["model"]["model_penalty"], protocol["model"]["attributes_penalty"]
    log("tables for every cutoff")
    pd = pair_data(g, ALL_CUTOFFS)
    # fit once per pair on the development cutoffs
    jobs = []
    for pair in PAIRS:
        packs = block_pack([(c, pd[pair][c]) for c in DEV])
        jobs.append((pair, "model", mnames, mpen, packs))
        jobs.append((pair, "attributes", anames, apen, packs))
    # bootstrap refits of the headline model for the coefficient plate
    head_packs = block_pack([(c, pd[HEADLINE][c]) for c in DEV])
    cjobs = [(mnames, mpen, head_packs, BOOT_SEED + 1 + n) for n in range(COEF_BOOT_N)]
    log("final fits and %d coefficient refits" % COEF_BOOT_N)
    with ProcessPoolExecutor(max_workers=min(16, os.cpu_count() or 1)) as ex:
        fut = [ex.submit(final_fit_job, j) for j in jobs]
        cfut = [ex.submit(coef_boot_job, j) for j in cjobs]
        fits = [f.result() for f in fut]
        cboots = [f.result() for f in cfut]
    blocks = {p: {} for p in PAIRS}
    for pair, kind, b in fits:
        blocks[pair][kind] = b
    head_block = blocks[HEADLINE]["model"]
    coef_rows = []
    for j, name in enumerate(mnames):
        # standardised coefficient: the fit already works on standardised inputs
        xs = [c[0][j] for c in cboots]
        coef_rows.append({"feature": name, "value": head_block["coef"][j], "lo": pct(xs, 0.025), "hi": pct(xs, 0.975)})
    log("scoring and bootstrap")
    loose = loose_dates()
    pair_results, wins_by_pair, order_cache = {}, {}, {}
    for pair in PAIRS:
        spec = {"model": blocks[pair]["model"], "attributes": blocks[pair]["attributes"]}
        best = protocol["best_rule"][pair]
        windows, windows_loose, per_window = [], [], []
        strict = to_dates(g, pair)
        ld = loose_for(pair, strict, loose)
        for c in FINAL:
            b = pd[pair][c]
            tab, y = b["table"], b["y"]
            orders = {m: order_for(m, tab, spec) for m in ("recency", "batch", "link", "attributes", "model")}
            order_cache[(pair, c)] = orders
            windows.append(make_window(tab, y, orders))
            yl = model.later_flags(tab["candidates"], ld, c)
            keep = {i for i in tab["candidates"] if not (ld.get(i) and ld[i] < c)}
            windows_loose.append(make_window(tab, yl, orders, keep))
            per_window.append({"cutoff": c, "to": model.add_months(c, model.LABEL_MONTHS), "candidates": len(tab["candidates"]),
                               "seeds": len(tab["seeds"]), "positives": sum(y.values()), "base_rate": sum(y.values()) / len(tab["candidates"]),
                               "positives_loose": sum(yl[i] for i in keep), "candidates_loose": len(keep)})
        wins_by_pair[pair] = (windows, windows_loose, per_window)
    # bootstrap jobs run in a pool, one per pair and label
    with ProcessPoolExecutor(max_workers=6) as ex:
        futs = {}
        for pair in PAIRS:
            windows, windows_loose, _ = wins_by_pair[pair]
            best = protocol["best_rule"][pair]
            ms = ["recency", "batch", "link", "attributes", "model"]
            futs[(pair, "strict")] = ex.submit(bootstrap, windows, ms, sorted({"model", best}), KS, best)
            futs[(pair, "loose")] = ex.submit(bootstrap, windows_loose, ["model", best], sorted({"model", best}), [K_PRIMARY], best)
        boots = {key: f.result() for key, f in futs.items()}
    curve_ks = CURVE_KS
    pairs_out = {}
    for pair in PAIRS:
        windows, windows_loose, per_window = wins_by_pair[pair]
        best = protocol["best_rule"][pair]
        bt = boots[(pair, "strict")]
        pos = sum(w["positives"] for w in per_window)
        cand = sum(w["candidates"] for w in per_window)
        rate = [w["base_rate"] for w in per_window]
        rnd = sum(rate) / len(rate)
        diff = bt["difference"][str(K_PRIMARY)]
        verdict = "too_few_positives" if pos < MIN_POSITIVES else ("beat" if (diff["lo"] is not None and diff["lo"] > 0) else "did_not_beat")
        pa = {}
        for kk in KS:
            sk = str(kk)
            pa[sk] = {"model": bt["precision"]["model"][sk], "rule": bt["precision"][best][sk], "random": rnd}
        # precision at longer k from the point orderings
        curve = {m: {} for m in ("model", best)}
        for m in curve:
            for kk in curve_ks:
                hits = 0
                for c in FINAL:
                    o = order_cache[(pair, c)][m]
                    y = pd[pair][c]["y"]
                    hits += sum(int(y[i]) for i in o[:kk])
                curve[m][str(kk)] = hits / (kk * len(FINAL))
        lb = boots[(pair, "loose")]
        lpos = sum(w["positives_loose"] for w in per_window)
        ld_diff = lb["difference"][str(K_PRIMARY)]
        lverdict = "too_few_positives" if lpos < MIN_POSITIVES else ("beat" if (ld_diff["lo"] is not None and ld_diff["lo"] > 0) else "did_not_beat")
        pairs_out[pair] = {
            "label": LABELS[pair], "verdict": verdict, "best_rule": best, "positives": pos, "candidates": cand,
            "base_rate": pos / cand, "windows": [[w["cutoff"], w["to"]] for w in per_window], "per_window": per_window,
            "precision_at": pa, "methods": {m: bt["precision"][m] for m in ("recency", "batch", "link", "attributes", "model")},
            "random_expected": rnd, "difference": bt["difference"], "auc": bt["auc"], "auc_difference": bt["auc_difference"],
            "auc_other_rules": None, "curve": {"ks": curve_ks, "values": curve},
            "label_sensitivity": {"positives_strict": pos, "positives_loose": lpos, "candidates_loose": sum(w["candidates_loose"] for w in per_window),
                                  "precision_at_20": {"model": lb["precision"]["model"][str(K_PRIMARY)], "rule": lb["precision"][best][str(K_PRIMARY)]},
                                  "difference_at_20": ld_diff, "verdict": lverdict}}
    # AUC for the rules that were not bootstrapped (point values only)
    for pair in PAIRS:
        windows = wins_by_pair[pair][0]
        pt = {}
        for m in ("recency", "batch", "link", "attributes", "model"):
            num = den = 0
            for w in windows:
                cnt = {i: 1 for i in range(w["n"])}
                a, b2 = auc_parts(w, m, cnt)
                num, den = num + a, den + b2
            pt[m] = num / den if den else None
        pairs_out[pair]["auc_all_methods"] = pt
    final = {"format": 1, "placeholder": False, "protocol_hash": protocol["protocol_hash"], "headline_pair": HEADLINE,
             "bootstrap": {"resamples": BOOT_N, "seed": BOOT_SEED}, "pairs": pairs_out}
    k.write_json(HERE, "final.json", final)
    model_json = {"format": 1, "placeholder": False, "seed": model.DEFAULT_SEED, "protocol_hash": protocol["protocol_hash"],
                  "pairs": {p: {"model": blocks[p]["model"], "attributes": blocks[p]["attributes"]} for p in PAIRS},
                  "fitted_on": DEV}
    k.write_json(HERE, "model.json", model_json)
    log("wrote out/final.json and out/model.json")
    ranked_and_network(g, pd, final, model_json, protocol)
    parity = neo4j_parity(g, backend)
    summary = make_summary(g, pd, protocol, final, coef_rows, parity)
    k.write_json(HERE, "summary.json", summary)
    plates(g, summary, final, protocol)
    log("done")


# ---------------------------------------------------------------- ranked list and network json

def cli_args(frm, to, cutoff, kk, method="model"):
    import argparse as ap
    return ap.Namespace(frm=frm, to=to, cutoff=cutoff, k=kk, method=method, edges=str(graph.EDGES), model=None, final=None,
                        seed=None, explain=None, format="json")


def ranked_and_network(g, pd, final, model_json, protocol):
    rankings = []
    for pair in CLI_PAIRS:
        to = PAIRS[pair]
        for c in FINAL:
            res = review.build_result(cli_args("us", to, c, 50), g, model_json, final)
            rankings.append({"pair": pair, "cutoff": c, "k": 50, "method_used": res["method_used"], "method_line": res["method_line"],
                             "rows": [{"rank": r["rank"], "id": r["id"], "score": r["score"]} for r in res["rows"]]})
    head = []
    spec = {**model_json["pairs"][HEADLINE], "best_rule": final["pairs"][HEADLINE]["best_rule"], "verdict": final["pairs"][HEADLINE]["verdict"]}
    for c in FINAL:
        r = model.rank(pd[HEADLINE][c]["table"], spec, "model", k=50)
        head.append({"pair": HEADLINE, "cutoff": c, "k": 50, "method_used": r["method_used"], "method_line": r["method_line"],
                     "rows": [{"rank": x["rank"], "id": x["id"], "score": x["score"]} for x in r["rows"]]})
    ranked = {"format": 1, "note": report.NOTE, "protocol_hash": protocol["protocol_hash"],
              "rankings": rankings,
              "headline": {"note": "Ordered with the same functions as review.py. The command line has no option for the combined UK or EU label.",
                           "rankings": head}}
    k.write_json(HERE, "ranked.json", ranked)
    results = []
    for pair in CLI_PAIRS:
        to = PAIRS[pair]
        best = final["pairs"][pair]["best_rule"]
        for c in ALL_CUTOFFS:
            used = None
            for method in ("model", best):
                res = review.build_result(cli_args("us", to, c, 25, method), g, model_json, final)
                if method != "model" and res["method_used"] == used:
                    continue
                if method == "model":
                    used = res["method_used"]
                results.append(res)
    positions = {}
    for n, res in enumerate(results):
        ids, edges = [], []
        for r in res["rows"][:25]:
            ids.append(r["id"])
        for r in res["rows"][:25]:
            for d in r["drivers"]:
                ids.append(d["id"])
                edges.append((r["id"], d["id"]))
        positions[n] = layout.layout(ids, edges)
    net = report.network_json(results, positions)
    out = HERE.parent.parent / "public" / "work" / PAGE
    out.mkdir(parents=True, exist_ok=True)
    (out / "network.json").write_text(json.dumps(net, separators=(",", ":"), ensure_ascii=True) + "\n", encoding="utf-8", newline="\n")
    log("wrote ranked.json and public/work/%s/network.json (%d views, %d bytes)" % (PAGE, len(net["views"]), (out / "network.json").stat().st_size))
    poster(net, final)


# ---------------------------------------------------------------- Neo4j parity

def neo4j_parity(g, backend):
    if backend != "neo4j":
        return None
    import neo4j_backend as nb
    try:
        with nb.Backend() as db:
            versions = db.versions()
            nb.load_graph(db, graph.EDGES, reset=True)
            diffs, checked = [], []
            for c in ALL_CUTOFFS:
                py = features.at_cutoff(c, path=str(graph.EDGES))
                ne = nb.at_cutoff(db, c)
                ok, d = nb.parity(ne, py)
                checked.append({"cutoff": c, "candidates": len(py["candidates"]), "match": ok, "differences": len(d)})
                diffs += d
    except nb.BackendUnavailable as e:
        log("Neo4j did not answer: %s" % e)
        sys.exit(4)
    return {"neo4j_parity": not diffs, "tolerance": 1e-6, "cutoffs_checked": checked, "differences": len(diffs),
            "compared_table": "headline label (seeds from the UK and the EU lists together)", "versions": versions}


# ---------------------------------------------------------------- summary

def edge_counts(g):
    by = {}
    for e in g["edges"]:
        by[e["type"]] = by.get(e["type"], 0) + 1
    holders = {}
    for e in g["edges"]:
        if e["type"] == "AT":
            holders.setdefault(e["dst"], []).append(e["src"])
    pairs = set()
    for hs in holders.values():
        for a, b in itertools.combinations(sorted(hs), 2):
            pairs.add((a, b))
    return by, len(pairs), len(holders)


def make_summary(g, pd, protocol, final, coef_rows, parity):
    by, addr_pairs, addr_n = edge_counts(g)
    prov = json.loads((OUT / "provenance.json").read_text(encoding="utf-8"))
    gleif_dates = sorted({p["accessed_utc"][:10] for p in prov if p["file"].startswith("rel-")})
    lag_prov = json.loads((graph.LAG / "out" / "provenance.json").read_text(encoding="utf-8"))
    lists_dates = {p["file"]: p["accessed_utc"][:10] for p in lag_prov}
    dev = json.loads((OUT / "dev.json").read_text(encoding="utf-8"))
    cut = {p: [] for p in PAIRS}
    for p in PAIRS:
        for c in DEV:
            t, y = pd[p][c]["table"], pd[p][c]["y"]
            cut[p].append({"cutoff": c, "kind": "development", "candidates": len(t["candidates"]), "seeds": len(t["seeds"]),
                           "positives": sum(y.values()), "candidates_next_to_seed": t["counts"]["candidates_next_to_seed"],
                           "candidates_with_link": t["counts"]["candidates_with_link"]})
        for w in final["pairs"][p]["per_window"]:
            t = pd[p][w["cutoff"]]["table"]
            cut[p].append({"cutoff": w["cutoff"], "kind": "final", "candidates": w["candidates"], "seeds": w["seeds"], "positives": w["positives"],
                           "candidates_next_to_seed": t["counts"]["candidates_next_to_seed"], "candidates_with_link": t["counts"]["candidates_with_link"]})
    head = final["pairs"][HEADLINE]
    s = {
        "format": 1,
        "protocol_hash": protocol["protocol_hash"],
        "headline_pair": HEADLINE,
        "pairs_tested": list(PAIRS),
        "pairs_not_possible": ("Only US to UK, US to EU and the combined UK or EU label can be tested. The other four directions "
                               "(UK to US, UK to EU, EU to US, EU to UK) are not possible with the data held, because the graph file holds "
                               "US-listed organisations only and has no UK or EU entries, links or later US dates. They were not run."),
        "dropped_test": "The held-out link test of plan 4 was dropped, so there is no plate for it.",
        "graph": {"listed_organisations": g["summary"]["listed_organisations"], "gleif_only_nodes": g["summary"]["gleif_only_nodes"],
                  "links_owned_by": by.get("OWNED_BY", 0), "links_supports": by.get("SUPPORTS", 0), "links_acts_for": by.get("ACTS_FOR", 0),
                  "links_linked": by.get("LINKED", 0), "links_parent_gleif": by.get("CONSOLIDATED_BY", 0),
                  "organisation_pairs_sharing_an_address": addr_pairs, "addresses_shared": addr_n,
                  "address_edges": by.get("AT", 0), "links_dropped_to_non_organisations": g["summary"]["ofac_links_dropped"]["to_non_entity"],
                  "links_dropped_unknown": g["summary"]["ofac_links_dropped"]["unknown"]},
        "cutoffs": cut,
        "development": {"selected": dev["selected"], "best_rule": dev["best_rule"],
                        "mean_precision_at_20": {p: {m: dev["methods"][p][m]["mean_p20"] for m in METHOD_ORDER} for p in PAIRS},
                        "mean_auc": {p: {m: dev["methods"][p][m]["mean_auc"] for m in METHOD_ORDER} for p in PAIRS}},
        "final": {p: {"verdict": final["pairs"][p]["verdict"], "best_rule": final["pairs"][p]["best_rule"],
                      "positives": final["pairs"][p]["positives"], "candidates": final["pairs"][p]["candidates"],
                      "precision_at_20": final["pairs"][p]["precision_at"]["20"], "difference_at_20": final["pairs"][p]["difference"]["20"],
                      "auc": final["pairs"][p]["auc"], "auc_difference": final["pairs"][p]["auc_difference"],
                      "later_listings_in_top_20": {m: round(final["pairs"][p]["methods"][m]["20"]["value"] * 2 * K_PRIMARY) for m in final["pairs"][p]["methods"]},
                      "label_sensitivity": final["pairs"][p]["label_sensitivity"]} for p in PAIRS},
        "coefficients": {"pair": HEADLINE, "refits": COEF_BOOT_N, "rows": coef_rows,
                         "note": "Coefficients are for standardised inputs. Intervals are the 2.5th and 97.5th percentiles of refits on resampled development rows."},
        "verdict_phrase": {p: ("did not beat the baseline" if final["pairs"][p]["verdict"] == "did_not_beat" else
                               ("beat the baseline" if final["pairs"][p]["verdict"] == "beat" else "no verdict")) for p in PAIRS},
        "leakage": ("OFAC links carry no date in the file. A link counts at a cutoff only if both organisations were on the US list before it, "
                    "and an address counts the same way. A later change to a link between two older entries cannot be seen, so the leak is bounded by this rule and not measured. "
                    "GLEIF parent records were read on %s and count at every cutoff, which is a small leak. Seeds and labels use list dates only. "
                    "No archived copy of the US list was used." % ", ".join(gleif_dates)),
        "label_note": "Labels match by tax number. UK and EU entries without a tax number count as negatives in the strict label.",
        "downloaded": {"lists": lists_dates, "gleif": gleif_dates},
        "bootstrap": {"resamples": BOOT_N, "seed": BOOT_SEED},
        "network_views_note": "The development cutoffs in network.json are scored by the final model, which was fitted on them, so they are not held out.",
        "tool": {"cli_pairs": list(CLI_PAIRS), "note": "review.py has no option for the combined UK or EU label."},
    }
    if parity:
        s["neo4j_parity"] = parity["neo4j_parity"]
        s["neo4j"] = parity
    return s


# ---------------------------------------------------------------- plates

def notes(lines, y, size=10):
    return [k.text(0, y + 14 * i, ln, size=size) for i, ln in enumerate(lines)]


def label_of(name):
    return FEATURE_TEXT.get(name, name)


def plate_links(s):
    gr = s["graph"]
    rows = [("Owned or controlled", gr["links_owned_by"]), ("Provides support to", gr["links_supports"]),
            ("Acts on behalf of", gr["links_acts_for"]), ("Owns or associate of", gr["links_linked"]),
            ("Parent company", gr["links_parent_gleif"]), ("Shared address pairs", gr["organisation_pairs_sharing_an_address"])]
    w, left, right = 320, 150, 262
    top = max(v for _, v in rows)
    body, y, desc = [k.text(0, 14, "Links between organisations")], 28, []
    for name, v in rows:
        body += [k.text(0, y + 12, name, size=11), k.rect(left, y + 2, max(v / top * (right - left), 1), 13, k.RECORD), k.text(w - 4, y + 13, f"{v:,}", k.TEXT, "end")]
        desc.append(f"{name}: {v}.")
        y += 24
    k.svg(HERE, "links.svg", w, y, "Links between listed organisations by type", " ".join(desc), body, PAGE)


def plate_candidates(s, narrow):
    w = 320 if narrow else 600
    left = 36
    body, desc, y = [], [], 0
    for pair in PAIRS:
        rows = s["cutoffs"][pair]
        top = max(r["candidates"] for r in rows)
        body.append(k.text(0, y + 14, LABELS[pair] + ": candidates", k.TEXT, size=12))
        slot = (w - left) / len(rows)
        base = y + 96
        body.append(k.line(left, base, w, base))
        for i, r in enumerate(rows):
            h = r["candidates"] / top * 58
            body += [k.rect(left + i * slot + 2, base - h, slot - 4, h, k.NEUTRAL if r["kind"] == "development" else k.RECORD, 0.55)]
            hp = max(r["positives"] / top * 58, 1) if r["positives"] else 0
            if hp:
                body.append(k.rect(left + i * slot + 2, base - hp, slot - 4, hp, k.IMAGE))
            body.append(k.text(left + i * slot + slot / 2, base + 12, r["cutoff"][2:7], anchor="middle", size=10))
            body.append(k.text(left + i * slot + slot / 2, base - h - 3, f"{r['positives']}", k.TEXT, "middle", 10))
        body.append(k.text(left - 5, base - 58 + 4, f"{top:,}", anchor="end", size=10))
        desc.append(f"{LABELS[pair]}: " + ", ".join(f"{r['cutoff']} {r['candidates']} candidates, {r['positives']} listed later" for r in rows) + ".")
        y += 122
    body += notes(["Grey bars: development cutoffs. Gold bars: final.", "Red part and the number above: listed within", "six months by the other list."] if narrow else
                  ["Grey bars are development cutoffs and gold bars are final.", "The red part, and the number above each bar, is the count listed within six months."], y + 4)
    k.svg(HERE, "candidates-narrow.svg" if narrow else "candidates.svg", w, y + (50 if narrow else 36), "Candidates and later listings at each cutoff", " ".join(desc), body, PAGE)


def plate_precision(final, narrow):
    w = 320 if narrow else 600
    left = 96 if narrow else 120
    right = w - 44
    colours = {"random": k.NEUTRAL, "recency": k.METHOD, "batch": k.METHOD, "link": k.METHOD, "attributes": k.METHOD, "model": k.RECORD}
    top = 0.0
    for p in PAIRS:
        for m in final["pairs"][p]["methods"].values():
            top = max(top, m["20"]["hi"] or 0)
    top = min(1.0, math.ceil(top * 10) / 10)
    sx = lambda v: left + v / top * (right - left)
    body, desc, y = [], [], 0
    for pair in PAIRS:
        fp = final["pairs"][pair]
        body.append(k.text(0, y + 14, f"{LABELS[pair]}, top {K_PRIMARY}, {fp['positives']} later" if narrow else f"{LABELS[pair]}: precision in the top {K_PRIMARY}, {fp['positives']} later listings", k.TEXT, size=12))
        y0 = y + 24
        rnd = fp["random_expected"]
        body.append(k.line(sx(rnd), y0 - 4, sx(rnd), y0 + 6 * 20, k.NEUTRAL, 1))
        for i, m in enumerate(METHOD_ORDER):
            yy = y0 + i * 20 + 10
            body.append(k.text(0, yy + 4, "random" if m == "random" else m, size=11, fill=k.TEXT if m == "model" else k.TEXT2))
            if m == "random":
                body.append(k.dot(sx(rnd), yy, 3.5, colours[m]))
                body.append(k.text(w - 4, yy + 4, f"{rnd:.3f}", k.TEXT, "end", 11))
                continue
            c = fp["methods"][m]["20"]
            body += [k.line(sx(c["lo"]), yy, sx(c["hi"]), yy, colours[m], 2), k.dot(sx(c["value"]), yy, 4, colours[m]),
                     k.text(w - 4, yy + 4, f"{c['value']:.3f}", k.TEXT, "end", 11)]
        desc.append(f"{LABELS[pair]}: random {rnd:.3f}, " + ", ".join(
            f"{m} {fp['methods'][m]['20']['value']:.3f} ({fp['methods'][m]['20']['lo']:.3f} to {fp['methods'][m]['20']['hi']:.3f})" for m in METHOD_ORDER[1:]) + ".")
        y = y0 + 6 * 20 + 16
    for t in range(0, int(round(top * 10)) + 1, 2 if top > 0.5 else 1):
        v = t / 10
        body += [k.line(sx(v), y - 8, sx(v), y - 3, k.RULE_STRONG), k.text(sx(v), y + 8, f"{v:.1f}", anchor="middle", size=10)]
    body += notes(["Dot: precision at 20, both final windows.", "Line: 95% interval. Grey line: chance."] if narrow else
                  ["Dot: precision at 20 over both final windows. Line: 95% interval. Grey line: chance."], y + 26)
    k.svg(HERE, "precision-narrow.svg" if narrow else "precision.svg", w, y + (60 if narrow else 46), "Precision in the top 20 for each method, final windows", " ".join(desc), body, PAGE)


def plate_curve(final, narrow):
    w = 320 if narrow else 600
    left, ph, pw = 36, 112, (w - 36 - 6)
    ks_ = final["pairs"][HEADLINE]["curve"]["ks"]
    top = 0.0
    for p in PAIRS:
        for m, vals in final["pairs"][p]["curve"]["values"].items():
            top = max(top, max(vals.values()))
        top = max(top, final["pairs"][p]["random_expected"])
    top = min(1.0, math.ceil(top * 10) / 10)
    sx = lambda kk: left + (math.log(kk) - math.log(ks_[0])) / (math.log(ks_[-1]) - math.log(ks_[0])) * pw
    sy = lambda v, base: base - v / top * 70
    body, desc, y = [], [], 0
    for pair in PAIRS:
        fp = final["pairs"][pair]
        best = fp["best_rule"]
        base = y + 96
        body += [k.text(0, y + 14, f"{LABELS[pair]}: top k" if narrow else f"{LABELS[pair]}: precision in the top k", k.TEXT, size=12), k.line(left, base, w, base),
                 k.line(left, base - 70, w, base - 70, k.RULE), k.text(left - 5, base - 66, f"{top:.1f}", anchor="end", size=10),
                 k.text(left - 5, base + 4, "0", anchor="end", size=10)]
        for name, colour in (("model", k.RECORD), (best, k.METHOD)):
            pts = " ".join(f"{sx(kk):.1f},{sy(fp['curve']['values'][name][str(kk)], base):.1f}" for kk in ks_)
            body.append(f'<polyline points="{pts}" fill="none" stroke="{colour}" stroke-width="2"/>')
        rnd = fp["random_expected"]
        body.append(k.line(left, sy(rnd, base), w, sy(rnd, base), k.NEUTRAL, 1))
        for kk in ks_:
            if kk in (10, 50, 100, 300):
                body.append(k.text(sx(kk), base + 12, str(kk), anchor="end" if kk == ks_[-1] else "middle", size=10))
        desc.append(f"{LABELS[pair]}: " + ", ".join(f"top {kk} model {fp['curve']['values']['model'][str(kk)]:.3f}, {best} {fp['curve']['values'][best][str(kk)]:.3f}" for kk in ks_) + f", chance {rnd:.3f}.")
        y += 124
    body += notes(["Gold: model. Blue: best simple rule for the pair.", "Grey: chance. The k axis is on a log scale."], y)
    k.svg(HERE, "curve-narrow.svg" if narrow else "curve.svg", w, y + 34, "Precision as the list gets longer, final windows", " ".join(desc), body, PAGE)


def plate_coefs(s, narrow):
    w = 320 if narrow else 600
    rows = sorted(s["coefficients"]["rows"], key=lambda r: -abs(r["value"]))
    lim = max(max(abs(r["lo"]), abs(r["hi"])) for r in rows)
    left = 150 if narrow else 190
    right = w - 6
    sx = lambda v: left + (v + lim) / (2 * lim) * (right - left)
    body, desc, y = [k.text(0, 14, "What the score leans on", k.TEXT, size=12)], [], 26
    body.append(k.line(sx(0), y - 6, sx(0), y + len(rows) * 20 - 4, k.RULE_STRONG, 1))
    graph_feats = set(features.FEATURES) - set(model.NON_GRAPH)
    for r in rows:
        colour = k.METHOD if r["feature"] in graph_feats else k.RECORD
        body += [k.text(0, y + 11, label_of(r["feature"]), size=11), k.line(sx(r["lo"]), y + 7, sx(r["hi"]), y + 7, colour, 2),
                 k.dot(sx(r["value"]), y + 7, 3.5, colour)]
        desc.append(f"{label_of(r['feature'])}: {r['value']:.3f} ({r['lo']:.3f} to {r['hi']:.3f}).")
        y += 20
    for v in (-0.2, 0, 0.2):
        body.append(k.text(sx(v), y + 8, f"{v:+.1f}" if v else "0", size=10, anchor="middle"))
    y += 18
    body += notes(["Right of 0 raises the score, left lowers it.", "Gold: US-list attributes. Blue: graph features.", "Bars: 95% interval of refits."] if narrow else
                  ["Right of 0 raises the score, left lowers it. Gold: US-list attributes. Blue: graph features. Bars: 95% interval of refits."], y + 12)
    k.svg(HERE, "coefs-narrow.svg" if narrow else "coefs.svg", w, y + (60 if narrow else 32), "Standardised coefficients of the headline model", " ".join(desc), body, PAGE)


def poster(net, final):
    view = next(v for v in net["views"] if v["pair"] == "us-eu" and v["cutoff"] == FINAL[0] and v["method"] == "model")
    w, h = 600, 430
    body = [k.text(0, 14, "Top 25 at 1 July 2025, US to EU", k.TEXT, size=12)]
    X = lambda v: 20 + (v if v is not None else 0.5) * (w - 40)
    Y = lambda v: 30 + (v if v is not None else 0.5) * (h - 60)
    pos = {n["id"]: (X(n["x"]), Y(n["y"])) for n in view["nodes"]}
    styles = {"link": (k.RECORD, 1.5), "parent": (k.METHOD, 1.5), "address": (k.IMAGE, 1.2), "link2": (k.NEUTRAL, 1)}
    for e in view["edges"]:
        c, wd = styles[e["rel"]]
        a, b = pos[e["a"]], pos[e["b"]]
        body.append(k.line(a[0], a[1], b[0], b[1], c, wd))
    for n in view["nodes"]:
        x, y = pos[n["id"]]
        if n["kind"] == "seed":
            body.append(k.rect(x - 3.5, y - 3.5, 7, 7, k.METHOD))
        else:
            r = 7 if n["rank"] <= 5 else 5
            if n["later"]:
                body.append(k.dot(x, y, r + 3.5, k.IMAGE))
            body.append(k.dot(x, y, r, k.RECORD))
            if n["rank"] <= 10:
                body.append(k.text(x, y - r - 5, str(n["rank"]), k.TEXT, "middle", 10))
    body += notes(["Gold dot: candidate, with rank on the first ten. Red ring: listed by the EU within six months.", "Blue square: already on the EU list at that date."], h - 22)
    cands = [n for n in view["nodes"] if n["kind"] == "candidate"]
    desc = "Network of the top 25 candidates at 2025-07-01 for US to EU, %d later-listed, %d seeds shown." % (
        sum(1 for n in cands if n["later"]), sum(1 for n in view["nodes"] if n["kind"] == "seed"))
    k.svg(HERE, "network-poster.svg", w, h, "The network around the top of the list, 1 July 2025", desc, body, PAGE)


def plates(g, s, final, protocol):
    plate_links(s)
    for narrow in (False, True):
        plate_candidates(s, narrow)
        plate_precision(final, narrow)
        plate_curve(final, narrow)
        plate_coefs(s, narrow)
    log("wrote plates")


# ---------------------------------------------------------------- main

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--stage", choices=["dev", "final"], default="dev")
    p.add_argument("--backend", choices=["python", "neo4j"], default="python")
    a = p.parse_args(argv)
    if a.stage == "dev":
        stage_dev()
    else:
        stage_final(a.backend)


if __name__ == "__main__":
    main()
