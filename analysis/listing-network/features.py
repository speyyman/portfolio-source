"""Graph features for each candidate organisation at one cutoff date. Standard library only.

    import features
    t = features.at_cutoff("2024-01-01")

Everything is computed from out/edges.json (format in README.md). Nothing at or after the cutoff is used:
an organisation is present at cutoff c only if its US listing date is before c, and a link counts only if both
ends are present (a GLEIF-only node is present at every cutoff). Seeds are present organisations that the UK
or EU had listed before c. Candidates are present organisations listed in the US since START, with a tax
number, that neither the UK nor the EU had listed before c."""
import datetime as dt
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import graph  # noqa: E402

START = "2022-02-24"
DAMPING, ITERATIONS, TOLERANCE = 0.85, 100, 1e-10
ORG_EDGES = {"OWNED_BY", "SUPPORTS", "ACTS_FOR", "LINKED", "CONSOLIDATED_BY"}
FEATURES = ["days_since_us", "n_programmes", "batch_mate", "has_lei", "action_size", "degree", "seed_nbrs_1", "seed_nbrs_2",
            "ppr", "adamic_adar", "addr_shares_seed", "addr_shares_any", "gleif_seed", "wcc_has_seed", "wcc_size"]
_cache = {}


def data(path=None):
    key = str(path or graph.EDGES)
    if key not in _cache:
        _cache[key] = graph.load(path or graph.EDGES)
    return _cache[key]


def present_nodes(g, cutoff):
    """{key: node} present at the cutoff."""
    return {n["key"]: n for n in g["nodes"] if (n["us_date"] and n["us_date"] < cutoff) or not n["listed_us"]}


def adjacency(g, present):
    """Undirected organisation graph (links between present nodes) and its GLEIF-only part. Parallel links collapse."""
    adj, gl = {}, {}
    for e in g["edges"]:
        if e["type"] in ORG_EDGES and e["src"] in present and e["dst"] in present and e["src"] != e["dst"]:
            for a, b in ((e["src"], e["dst"]), (e["dst"], e["src"])):
                adj.setdefault(a, set()).add(b)
                if e["type"] == "CONSOLIDATED_BY":
                    gl.setdefault(a, set()).add(b)
    return adj, gl


def components(adj):
    """Weakly connected components: {node: component id}, {component id: size}."""
    comp, size = {}, {}
    for start in sorted(adj):
        if start in comp:
            continue
        stack, comp[start], n = [start], start, 0
        while stack:
            v = stack.pop()
            n += 1
            for w in adj[v]:
                if w not in comp:
                    comp[w] = start
                    stack.append(w)
        size[start] = n
    return comp, size


def personalised_pagerank(adj, seeds):
    """r = (1 - d) s + d P r, s uniform over seeds that have a link, no redistribution of dangling mass.
    Returns ({node: score}, iterations used)."""
    sources = sorted(v for v in seeds if v in adj)
    if not sources:
        return {}, 0
    tele = 1.0 / len(sources)
    nodes = sorted(adj)
    chosen = set(sources)
    r = {v: (tele if v in chosen else 0.0) for v in nodes}
    base = {v: ((1 - DAMPING) * tele if v in chosen else 0.0) for v in nodes}
    for step in range(1, ITERATIONS + 1):
        nxt = dict(base)
        for v in nodes:
            share = DAMPING * r[v] / len(adj[v])
            for w in adj[v]:
                nxt[w] += share
        change = sum(abs(nxt[v] - r[v]) for v in nodes)
        r = nxt
        if change < TOLERANCE:
            return r, step
    return r, ITERATIONS


def at_cutoff(cutoff, path=None, start=START):
    """Features for every candidate at `cutoff` ('YYYY-MM-DD').
    -> {"cutoff", "seeds": [ofac ids], "candidates": [ofac ids], "features": {ofac id: {name: number}}, "counts": {...}}"""
    g = data(path)
    present = present_nodes(g, cutoff)
    adj, gl = adjacency(g, present)
    listed = {k: n for k, n in present.items() if n["listed_us"]}
    seeds = {k for k, n in listed.items() if (n["uk_date"] and n["uk_date"] < cutoff) or (n["eu_date"] and n["eu_date"] < cutoff)}
    cands = sorted((k for k, n in listed.items() if n["us_date"] >= start and n["inn"]
                    and not (n["uk_date"] and n["uk_date"] < cutoff) and not (n["eu_date"] and n["eu_date"] < cutoff)), key=lambda k: int(k[5:]))
    comp, size = components(adj)
    seed_comps = {comp[s] for s in seeds if s in comp}
    ppr, steps = personalised_pagerank(adj, seeds)
    holders = {}
    for e in g["edges"]:
        if e["type"] == "AT" and e["src"] in listed:
            holders.setdefault(e["dst"], set()).add(e["src"])
    held = {}
    for a, orgs in holders.items():
        for o in orgs:
            held.setdefault(o, set()).add(a)
    action_size, seed_days = {}, {listed[s]["us_date"] for s in seeds}
    for n in g["nodes"]:
        if n["listed_us"] and n["us_date"]:
            action_size[n["us_date"]] = action_size.get(n["us_date"], 0) + 1
    today = dt.date.fromisoformat(cutoff)
    out = {}
    for k in cands:
        n, nb = listed[k], adj.get(k, set())
        two = set()
        for w in nb:
            two |= adj[w]
        two -= nb | {k}
        aa = sum(len(adj[w] & seeds - {k}) / math.log(len(adj[w])) for w in nb if len(adj[w]) > 1)
        others = set().union(*(holders[a] for a in held.get(k, ()))) - {k} if held.get(k) else set()
        out[n["ofac_id"]] = {
            "days_since_us": (today - dt.date.fromisoformat(n["us_date"])).days,
            "n_programmes": len(n["programmes"]),
            "batch_mate": int(n["us_date"] in seed_days),
            "has_lei": int(bool(n["lei"])),
            "action_size": action_size[n["us_date"]],
            "degree": len(nb),
            "seed_nbrs_1": len(nb & seeds),
            "seed_nbrs_2": len(two & seeds),
            "ppr": ppr.get(k, 0.0),
            "adamic_adar": aa,
            "addr_shares_seed": int(bool(others & seeds)),
            "addr_shares_any": int(bool(others)),
            "gleif_seed": int(bool(gl.get(k, set()) & seeds)),
            "wcc_has_seed": int(k in comp and comp[k] in seed_comps),
            "wcc_size": size.get(comp.get(k), 1),
        }
    pairs = sum(len(v) for v in adj.values()) // 2
    counts = {"present_nodes": len(present), "present_listed": len(listed), "seeds": len(seeds), "candidates": len(cands),
              "graph_nodes": len(adj), "graph_links": pairs, "components": len(size), "ppr_iterations": steps,
              "candidates_with_link": sum(1 for k in cands if adj.get(k)), "candidates_next_to_seed": sum(1 for k in cands if adj.get(k, set()) & seeds)}
    return {"cutoff": cutoff, "seeds": sorted((listed[s]["ofac_id"] for s in seeds), key=int),
            "candidates": [k[5:] for k in cands], "features": out, "counts": counts}


if __name__ == "__main__":
    import json
    print(json.dumps(at_cutoff(sys.argv[1] if len(sys.argv) > 1 else "2024-01-01")["counts"], indent=1))
