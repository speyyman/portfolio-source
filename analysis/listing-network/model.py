"""Statistical model and simple rules for listnet. Standard library only.

A logistic regression (graph and statistical machine learning on the published lists) with standardised
inputs, an L2 penalty, fixed starting values from a seeded generator, and plain gradient descent for a fixed
number of steps. The same code is used by build.py to fit and by review.py to rank.

Objective for n rows, z the standardised features, w the coefficients, b the intercept:
    mean log loss + (penalty / 2) * sum(w_j ** 2)          (the intercept is not penalised)
Score: logit = b + sum_j w_j * z_j, probability = 1 / (1 + exp(-logit)).
Contribution of feature j = w_j * z_j. The contributions plus b add up to the logit exactly.

A table is what features.at_cutoff returns: {"candidates": [ids], "seeds": [ids], "features": {id: {name: value}}}.
Methods: random, recency, batch, link, attributes, model. The rules are baselines B0 to B3 of the plan.
`attributes` (B4) is a logistic regression on the non-graph features only. `model` (M) uses all features.

Spec for rank(): {"model": block | None, "attributes": block | None, "best_rule": name | None, "verdict": text}.
A block is what fit() returns: {"names", "intercept", "coef", "mean", "scale", "penalty", "iterations", "seed"}.
"""
import calendar
import datetime as dt
import math
import random

NON_GRAPH = ["days_since_us", "n_programmes", "batch_mate", "has_lei", "action_size"]
RULES = ("random", "recency", "batch", "link", "attributes")
METHODS = ("model",) + RULES
LABEL_MONTHS = 6
DEFAULT_SEED = 20261215


class ModelError(ValueError):
    pass


# ---------------------------------------------------------------- dates

def add_months(iso, n):
    d = dt.date.fromisoformat(iso)
    m = d.month - 1 + n
    y, m = d.year + m // 12, m % 12 + 1
    return dt.date(y, m, min(d.day, calendar.monthrange(y, m)[1])).isoformat()


def later_flags(ids, to_dates, cutoff, months=LABEL_MONTHS):
    """{id: True if the target list dated the organisation in [cutoff, cutoff + months)}."""
    end = add_months(cutoff, months)
    return {i: bool(to_dates.get(i) and cutoff <= to_dates[i] < end) for i in ids}


# ---------------------------------------------------------------- logistic regression

def sigmoid(x):
    if x >= 0:
        return 1.0 / (1.0 + math.exp(-min(x, 700.0)))
    e = math.exp(max(x, -700.0))
    return e / (1.0 + e)


def standardise(rows, names):
    """Mean and scale (population standard deviation, 1.0 where it is zero) of each named column."""
    n = len(rows)
    mean = [sum(r[j] for r in rows) / n for j in range(len(names))]
    scale = []
    for j in range(len(names)):
        v = sum((r[j] - mean[j]) ** 2 for r in rows) / n
        scale.append(math.sqrt(v) if v > 0 else 1.0)
    return mean, scale


def matrix(feats, ids, names):
    return [[float(feats[i][n]) for n in names] for i in ids]


def fit(feats, ids, labels, names, penalty=1.0, iterations=300, seed=DEFAULT_SEED, lr=None):
    """feats {id: {name: value}}, labels {id: 0 or 1}. Returns a block. Same input gives the same block."""
    if not ids:
        raise ModelError("nothing to fit")
    X = matrix(feats, ids, names)
    y = [float(labels[i]) for i in ids]
    mean, scale = standardise(X, names)
    Z = [[(x - mean[j]) / scale[j] for j, x in enumerate(row)] for row in X]
    n, d = len(Z), len(names)
    if lr is None:
        lr = min(0.5, 1.0 / (0.25 * d + penalty + 1e-9))
    rng = random.Random(seed)
    w = [rng.uniform(-0.01, 0.01) for _ in range(d)]
    b = 0.0
    for _ in range(iterations):
        gw, gb = [0.0] * d, 0.0
        for row, t in zip(Z, y):
            e = sigmoid(b + sum(wj * zj for wj, zj in zip(w, row))) - t
            gb += e
            for j in range(d):
                gw[j] += e * row[j]
        b -= lr * gb / n
        w = [wj - lr * (g / n + penalty * wj) for wj, g in zip(w, gw)]
    return {"names": list(names), "intercept": b, "coef": w, "mean": mean, "scale": scale, "penalty": penalty,
            "iterations": iterations, "seed": seed}


def score_one(block, f):
    """-> (probability, logit, {name: contribution}). Contributions plus intercept equal the logit."""
    contrib = {}
    for name, w, m, s in zip(block["names"], block["coef"], block["mean"], block["scale"]):
        contrib[name] = w * (float(f[name]) - m) / s
    logit = block["intercept"] + sum(contrib.values())
    return sigmoid(logit), logit, contrib


# ---------------------------------------------------------------- ordering

def order(method, table, spec, seed=DEFAULT_SEED):
    """Candidate IDs, best first, ties broken by the numeric ID so the order never depends on hash order."""
    ids = sorted(table["candidates"], key=int)
    f = table["features"]
    if method == "random":
        rng = random.Random(seed)
        rng.shuffle(ids)
        return ids
    if method == "recency":
        return sorted(ids, key=lambda i: (f[i]["days_since_us"], int(i)))
    if method == "batch":
        return sorted(ids, key=lambda i: (-f[i]["batch_mate"], f[i]["days_since_us"], int(i)))
    if method == "link":
        return sorted(ids, key=lambda i: (-(f[i]["seed_nbrs_1"] > 0), f[i]["days_since_us"], int(i)))
    if method in ("model", "attributes"):
        block = spec.get(method)
        if not block:
            raise ModelError("no fitted %s block for this pair" % method)
        sc = {i: score_one(block, f[i])[1] for i in ids}
        return sorted(ids, key=lambda i: (-sc[i], int(i)))
    raise ModelError("unknown method %r" % method)


def resolve(method, spec):
    """-> (method used, one line or None). If the backtest says the model lost to a rule, rank by that rule."""
    if method == "model" and spec.get("verdict") == "did_not_beat":
        rule = spec.get("best_rule")
        if not rule or rule not in RULES:
            raise ModelError("the backtest says the model lost but names no simple rule")
        return rule, ("Ordered by the simple rule '%s' because the model did not beat it in the backtest for this pair." % rule)
    return method, None


def rank(table, spec, method="model", k=20, drivers_fn=None, seed=DEFAULT_SEED):
    """Ranked rows with feature values, contributions and the IDs of the listed neighbours that drove the score.
    -> {"method_requested", "method_used", "method_line", "rows"}. Each row:
    {"rank", "id", "score", "logit", "features", "contributions", "drivers"}.
    score, logit and contributions are None for rules that are not a fitted model."""
    used, line = resolve(method, spec)
    ids = order(used, table, spec, seed)
    block = spec.get(used) if used in ("model", "attributes") else None
    rows = []
    for pos, i in enumerate(ids[:k], 1):
        f = table["features"][i]
        prob = logit = contrib = None
        if block:
            prob, logit, c = score_one(block, f)
            prob, logit, contrib = round(prob, 6), round(logit, 6), {n: round(v, 6) for n, v in c.items()}
        rows.append({"rank": pos, "id": i, "score": prob, "logit": logit,
                     "features": {n: round(float(v), 6) for n, v in f.items()}, "contributions": contrib,
                     "drivers": drivers_fn(i) if drivers_fn else []})
    return {"method_requested": method, "method_used": used, "method_line": line, "rows": rows}


# ---------------------------------------------------------------- neighbours that drove a score

def make_drivers_fn(g, cutoff, table, cap=8):
    """Function id -> [{"id", "rel"}]: organisations already on the other list at the cutoff that sit near the
    candidate. rel is link (stated link), parent (GLEIF record), address (shared address) or link2 (two links away).
    Only organisations on the US list are named by ID. A GLEIF-only company is never written."""
    import features
    present = features.present_nodes(g, cutoff)
    adj, gl = features.adjacency(g, present)
    seeds = {"ofac:" + s for s in table["seeds"]}
    holders, held = {}, {}
    for e in g["edges"]:
        if e["type"] == "AT" and e["src"] in present:
            holders.setdefault(e["dst"], set()).add(e["src"])
            held.setdefault(e["src"], set()).add(e["dst"])
    order_rel = {"link": 0, "parent": 1, "address": 2, "link2": 3}

    def drivers(i):
        k = "ofac:" + i
        nb = adj.get(k, set())
        found = {}
        for s in sorted(nb & seeds):
            found[s] = "parent" if s in gl.get(k, set()) else "link"
        for a in held.get(k, ()):
            for s in holders[a] & seeds - {k}:
                found.setdefault(s, "address")
        for w in nb:
            for s in adj[w] & seeds - {k}:
                found.setdefault(s, "link2")
        out = sorted(((order_rel[r], int(s[5:]), r) for s, r in found.items() if s.startswith("ofac:")))
        return [{"id": str(n), "rel": r} for _, n, r in out[:cap]]
    return drivers
