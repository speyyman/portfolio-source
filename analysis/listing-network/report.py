"""Output writers for listnet: table, JSON, CSV, one-file HTML, and the network JSON for the site plate.
Standard library only. Nothing here writes a name. Rows hold OFAC IDs, scores, feature values and dates only.

=====================================================================================================
JSON FORMAT NOTE (for the interactive plate, src/components/NetworkFigure.tsx)
=====================================================================================================
`network_json(results, positions=None)` returns the object written to
public/work/listing-network/network.json. All keys are plain JSON. Numbers are rounded to 6 places.

{
 "format": 1,
 "note": "A ranking for review. It is not a finding about any organisation.",
 "feature_order": ["days_since_us", "n_programmes", ... ],        # same order as features.FEATURES
 "views": [ View, ... ]                                            # one per (pair, cutoff, method)
}

View = {
 "pair":        "us-eu",                   # "us-eu" or "us-uk" (list A to list B)
 "cutoff":      "2025-07-01",              # ISO date; only data before it was used
 "method":      "model",                   # method asked for
 "method_used": "model" | "recency" | ...  # method that ordered the rows (a simple rule when the model lost)
 "method_line": "..." | null,              # one line shown when method_used differs from method
 "backtest": {                             # same block the command line prints before any ranking
     "label": "backtest" | "no backtest yet",
     "verdict": "beat" | "did_not_beat" | "too_few_positives" | "no_backtest",
     "best_rule": "batch" | "recency" | "link" | null,
     "positives": 77, "candidates": 5668,
     "precision_at": {"25": {"model": {"value": 0.28, "lo": 0.12, "hi": 0.44},
                             "rule":  {"value": 0.20, "lo": 0.08, "hi": 0.36},
                             "random": 0.014}, "50": {...}, "100": {...}}
 },
 "labels_available": true | false,         # false when the six month window after the cutoff is not in the data
 "nodes": [ Node, ... ],
 "edges": [ {"a": "6824", "b": "1234", "rel": "link" | "link2" | "address" | "parent"}, ... ]
}

Node = {
 "id":   "6824",                           # OFAC entry ID of an organisation. Never a name. Unique inside a view.
 "kind": "candidate" | "seed",             # candidate: ranked row (top 25). seed: already on list B at the cutoff
 "rank": 3 | null,                         # 1 is the top row. null for seeds
 "score": 0.123456 | null,                 # model probability. null for seeds and for rule-ordered rows
 "later": true | false | null,             # listed by list B within six months after the cutoff. null = unknown or seed
 "x": 0.31 | null, "y": 0.77 | null,       # 0 to 1, from layout.py, filled by the caller. null when no layout was given
 "features":      {"degree": 4, ...} | null,       # value of every feature for a candidate, null for a seed
 "contributions": {"degree": 0.21, ...} | null     # coefficient times standardised value, null for rules and seeds
}

An edge joins a candidate to a seed that drove its score:
 link    the list states a link between the two organisations
 link2   the seed is two links away
 address a shared address
 parent  a GLEIF parent or child record
Edge ends are always IDs of nodes in the same view. IDs of GLEIF-only companies are never written.
=====================================================================================================
"""
import csv
import html
import io
import json

NOTE = "A ranking for review. It is not a finding about any organisation."
FORMAT = 1
REL_ORDER = {"link": 0, "parent": 1, "address": 2, "link2": 3}


def r6(x):
    return None if x is None else round(float(x), 6)


# ---------------------------------------------------------------- backtest block text

def _pct(d):
    if not isinstance(d, dict):
        return "n/a"
    s = "%.3f" % d["value"]
    if d.get("lo") is not None and d.get("hi") is not None:
        s += " (%.3f to %.3f)" % (d["lo"], d["hi"])
    return s


def backtest_lines(bt):
    """The backtest block as plain lines. It always comes first in every output."""
    a, b = bt["pair"].split("-")
    out = ["BACKTEST FOR THIS PAIR (%s)" % bt["label"].upper() if bt["label"] != "backtest" else "BACKTEST FOR THIS PAIR",
           "  pair: list %s ranked against later listings by list %s" % (a.upper(), b.upper())]
    if bt.get("placeholder"):
        out.append("  NO BACKTEST YET. The model file is a placeholder written by a test helper and no held-out result exists.")
    else:
        if bt.get("windows"):
            out.append("  final windows: " + ", ".join("%s to %s" % tuple(w) for w in bt["windows"]))
        out.append("  candidates %s, later listings %s%s" % (
            bt.get("candidates"), bt.get("positives"),
            (", base rate %.4f" % bt["base_rate"]) if bt.get("base_rate") is not None else ""))
        for k in sorted(bt.get("precision_at", {}), key=int):
            p = bt["precision_at"][k]
            out.append("  precision at %s: model %s | best rule (%s) %s | random %s" % (
                k, _pct(p.get("model")), bt.get("best_rule") or "none", _pct(p.get("rule")),
                "n/a" if p.get("random") is None else "%.3f" % p["random"]))
    out.append("  verdict: " + bt["verdict_text"])
    return out


# ---------------------------------------------------------------- table

def top_features(row, n=3):
    c = row.get("contributions") or {}
    items = sorted(c.items(), key=lambda kv: (-abs(kv[1]), kv[0]))[:n]
    return ", ".join("%s %+.2f" % (name, v) for name, v in items) if items else "-"


def to_table(res):
    L = backtest_lines(res["backtest"])
    L.append("")
    L.append(NOTE)
    L.append("")
    L.append("listnet | list %s to list %s | cutoff %s | showing %d of %d candidates" % (
        res["from"].upper(), res["to"].upper(), res["cutoff"], len(res["rows"]), res["counts"]["candidates"]))
    L.append(res["inputs_line"])
    if res.get("method_line"):
        L.append(res["method_line"])
    L.append("ordered by: %s" % res["method_used"])
    if not res["rows"]:
        L.append("")
        L.append(res.get("empty_message") or "No candidates at this cutoff.")
    else:
        lab = res["labels"]
        L.append("")
        L.append("%5s  %10s  %9s  %-6s  %-58s  %s" % ("rank", "id", "score", "later", "top features (contribution to the log odds)", "seeds that drove it"))
        for r in res["rows"]:
            later = "-" if r["later"] is None else ("yes" if r["later"] else "no")
            sc = "-" if r["score"] is None else "%.4f" % r["score"]
            drv = " ".join("%s:%s" % (d["id"], d["rel"]) for d in r["drivers"]) or "-"
            L.append("%5d  %10s  %9s  %-6s  %-58s  %s" % (r["rank"], r["id"], sc, later, top_features(r), drv))
        L.append("")
        if lab["available"]:
            L.append("In this list: %d of %d rows were listed by list %s within %d months after the cutoff (precision %.3f)." % (
                lab["hits"], len(res["rows"]), res["to"].upper(), lab["months"], lab["precision"]))
        else:
            L.append("Later listings are not marked: the %d month window after the cutoff runs past the latest date in the graph file." % lab["months"])
    L.append("")
    L.append(NOTE)
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- JSON and CSV

def to_json(res):
    """Key order is fixed: the backtest block comes first, then the note."""
    bt = dict(res["backtest"])
    ordered = {"backtest": bt, "note": NOTE}
    for k, v in res.items():
        if k not in ordered:
            ordered[k] = v
    return json.dumps(ordered, indent=1, ensure_ascii=True) + "\n"


def to_csv(res, feature_names):
    buf = io.StringIO(newline="")
    for line in backtest_lines(res["backtest"]) + ["", NOTE, "ordered by: " + res["method_used"]]:
        buf.write(("# " + line).rstrip() + "\n")
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["rank", "id", "score", "later", "drivers"] + feature_names + ["c_" + n for n in feature_names])
    for r in res["rows"]:
        f, c = r["features"], r["contributions"] or {}
        w.writerow([r["rank"], r["id"], "" if r["score"] is None else r["score"],
                    "" if r["later"] is None else int(r["later"]),
                    " ".join("%s:%s" % (d["id"], d["rel"]) for d in r["drivers"])]
                   + [f.get(n, "") for n in feature_names] + [c.get(n, "") for n in feature_names])
    return buf.getvalue()


# ---------------------------------------------------------------- network JSON for the site plate

def network_json(results, positions=None, limit=25):
    """results: list of review results (dicts as built by review.build_result).
    positions: optional {view index: {id: (x, y)}} from layout.py. Missing positions are written as null."""
    views = []
    names = None
    for i, res in enumerate(results):
        if names is None and res["rows"]:
            names = list(res["rows"][0]["features"])
        pos = (positions or {}).get(i, {})
        nodes, edges, seen = [], [], set()
        for r in res["rows"][:limit]:
            x, y = pos.get(r["id"], (None, None))
            nodes.append({"id": r["id"], "kind": "candidate", "rank": r["rank"], "score": r6(r["score"]), "later": r["later"],
                          "x": r6(x), "y": r6(y), "features": {k: r6(v) for k, v in r["features"].items()},
                          "contributions": ({k: r6(v) for k, v in r["contributions"].items()} if r["contributions"] else None)})
            seen.add(r["id"])
        for r in res["rows"][:limit]:
            for d in r["drivers"]:
                if d["id"] not in seen:
                    x, y = pos.get(d["id"], (None, None))
                    nodes.append({"id": d["id"], "kind": "seed", "rank": None, "score": None, "later": None,
                                  "x": r6(x), "y": r6(y), "features": None, "contributions": None})
                    seen.add(d["id"])
                edges.append({"a": r["id"], "b": d["id"], "rel": d["rel"]})
        edges = sorted({(e["a"], e["b"], e["rel"]) for e in edges}, key=lambda t: (int(t[0]), int(t[1]), REL_ORDER[t[2]]))
        bt = res["backtest"]
        views.append({"pair": bt["pair"], "cutoff": res["cutoff"], "method": res["method_requested"], "method_used": res["method_used"],
                      "method_line": res.get("method_line"),
                      "backtest": {k: bt.get(k) for k in ("label", "verdict", "best_rule", "positives", "candidates", "precision_at")},
                      "labels_available": res["labels"]["available"], "nodes": nodes,
                      "edges": [{"a": a, "b": b, "rel": rel} for a, b, rel in edges]})
    return {"format": FORMAT, "note": NOTE, "feature_order": names or [], "views": views}


# ---------------------------------------------------------------- one-file HTML

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>listnet review list, %(pair)s, cutoff %(cutoff)s</title>
<style>
:root { color-scheme: light dark; --bg:#fbfaf7; --fg:#1d1d1b; --mute:#5c5a54; --line:#d9d5ca; --card:#f1eee6; --acc:#2d5f8a;
        --seed:#b4571f; --cand:#2d5f8a; --later:#2f7d4f; --warn:#8a5a00; }
@media (prefers-color-scheme: dark) {
  :root { --bg:#161715; --fg:#ecebe6; --mute:#a3a198; --line:#3a3b37; --card:#20211e; --acc:#7fb2dc;
          --seed:#e49a63; --cand:#7fb2dc; --later:#6fc58f; --warn:#e0b252; } }
body { margin:0; padding:1.25rem; background:var(--bg); color:var(--fg); font:15px/1.5 system-ui, sans-serif; }
main { max-width:68rem; margin:0 auto; }
h1 { font-size:1.25rem; margin:0 0 .5rem; }
.bt { background:var(--card); border:1px solid var(--line); border-radius:6px; padding:.75rem 1rem; margin:.75rem 0; }
.bt pre { margin:0; white-space:pre-wrap; font:13px/1.45 ui-monospace, Consolas, monospace; }
.nobt { border-color:var(--warn); }
.note { font-weight:600; margin:.5rem 0; }
.grid { display:grid; grid-template-columns:minmax(0,3fr) minmax(0,2fr); gap:1rem; align-items:start; }
@media (max-width:52rem) { .grid { grid-template-columns:1fr; } }
table { border-collapse:collapse; width:100%%; font-size:13px; }
th, td { text-align:left; padding:.3rem .45rem; border-bottom:1px solid var(--line); vertical-align:top; }
th { color:var(--mute); font-weight:600; }
td.n, th.n { text-align:right; font-variant-numeric:tabular-nums; }
tr.row { cursor:pointer; }
tr.row:hover, tr.row:focus { background:var(--card); outline:none; }
tr.sel { background:var(--card); box-shadow:inset 3px 0 0 var(--acc); }
.panel { background:var(--card); border:1px solid var(--line); border-radius:6px; padding:.75rem 1rem; position:sticky; top:.5rem; }
svg { width:100%%; height:auto; max-height:22rem; display:block; }
svg text { fill:var(--fg); font-size:11px; }
.legend { color:var(--mute); font-size:12px; margin:.25rem 0; }
.legend span { margin-right:.9rem; }
.dot { display:inline-block; width:.7rem; height:.7rem; border-radius:50%%; margin-right:.25rem; vertical-align:middle; }
ul.c { list-style:none; margin:.4rem 0 0; padding:0; font-size:12.5px; }
ul.c li { display:flex; justify-content:space-between; border-bottom:1px dotted var(--line); padding:.1rem 0; }
</style>
</head>
<body>
<main>
<h1>listnet review list: list %(from)s to list %(to)s, cutoff %(cutoff)s</h1>
<div class="bt%(btclass)s"><pre>%(backtest)s</pre></div>
<p class="note">%(note)s</p>
<p class="legend">%(inputs)s %(methodline)s Ordered by: %(method)s. %(labelline)s</p>
<div class="grid">
<div>
<table>
<thead><tr><th class="n">rank</th><th class="n">id</th><th class="n">score</th><th>later</th><th>top features</th></tr></thead>
<tbody id="rows"></tbody>
</table>
%(empty)s
</div>
<div class="panel">
<strong id="sel">Select a row</strong>
<svg id="net" viewBox="0 0 320 260" role="img" aria-label="Links from the selected organisation to the listed organisations that drove its score"></svg>
<div class="legend"><span><i class="dot" style="background:var(--cand)"></i>selected</span><span><i class="dot" style="background:var(--seed)"></i>already on the other list</span></div>
<ul class="c" id="contrib"></ul>
</div>
</div>
<p class="note">%(note)s</p>
</main>
<script type="application/json" id="data">%(data)s</script>
<script>
(function () {
  var D = JSON.parse(document.getElementById("data").textContent);
  var tb = document.getElementById("rows"), net = document.getElementById("net");
  var sel = document.getElementById("sel"), con = document.getElementById("contrib");
  var colour = {link: "var(--seed)", link2: "var(--mute)", address: "var(--warn)", parent: "var(--acc)"};
  function top(r) {
    var c = r.contributions || {}, k = Object.keys(c).sort(function (a, b) { return Math.abs(c[b]) - Math.abs(c[a]) || (a < b ? -1 : 1); });
    return k.slice(0, 3).map(function (n) { return n + " " + (c[n] >= 0 ? "+" : "") + c[n].toFixed(2); }).join(", ") || "-";
  }
  function show(i) {
    var r = D.rows[i], n = r.drivers.length, s = "", j;
    var rows = tb.children;
    for (j = 0; j < rows.length; j++) rows[j].className = "row" + (j === i ? " sel" : "");
    sel.textContent = "Entry " + r.id + ", rank " + r.rank;
    for (j = 0; j < n; j++) {
      var a = 2 * Math.PI * j / Math.max(n, 1) - Math.PI / 2, x = 160 + 110 * Math.cos(a), y = 130 + 95 * Math.sin(a);
      s += '<line x1="160" y1="130" x2="' + x.toFixed(1) + '" y2="' + y.toFixed(1) + '" stroke="' + (colour[r.drivers[j].rel] || "var(--mute)") + '" stroke-width="1.5"' +
           (r.drivers[j].rel === "link2" ? ' stroke-dasharray="4 3"' : "") + "/>";
      s += '<circle cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="6" fill="var(--seed)"/>';
      s += '<text x="' + x.toFixed(1) + '" y="' + (y + (y > 130 ? 18 : -10)).toFixed(1) + '" text-anchor="middle">' + r.drivers[j].id + " " + r.drivers[j].rel + "</text>";
    }
    s += '<circle cx="160" cy="130" r="9" fill="var(--cand)"/><text x="160" y="116" text-anchor="middle">' + r.id + "</text>";
    if (!n) s += '<text x="160" y="170" text-anchor="middle">No listed neighbour drove this score.</text>';
    net.innerHTML = s;
    var c = r.contributions, h = "", names = c ? Object.keys(c) : [];
    names.sort(function (a, b) { return Math.abs(c[b]) - Math.abs(c[a]) || (a < b ? -1 : 1); });
    for (j = 0; j < names.length; j++)
      h += "<li><span>" + names[j] + " = " + r.features[names[j]] + "</span><span>" + (c[names[j]] >= 0 ? "+" : "") + c[names[j]].toFixed(3) + "</span></li>";
    if (!c) h = "<li><span>Ordered by a simple rule. No model contributions.</span></li>";
    con.innerHTML = h;
  }
  D.rows.forEach(function (r, i) {
    var tr = document.createElement("tr");
    tr.className = "row"; tr.tabIndex = 0;
    tr.innerHTML = '<td class="n">' + r.rank + '</td><td class="n">' + r.id + '</td><td class="n">' + (r.score === null ? "-" : r.score.toFixed(4)) +
                   "</td><td>" + (r.later === null ? "-" : (r.later ? "yes" : "no")) + "</td><td>" + top(r) + "</td>";
    tr.addEventListener("click", function () { show(i); });
    tr.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); show(i); } });
    tb.appendChild(tr);
  });
  if (D.rows.length) show(0);
})();
</script>
</body>
</html>
"""


def to_html(res):
    lab = res["labels"]
    if lab["available"]:
        labelline = "In this list %d of %d rows were listed later by list %s within %d months (precision %.3f)." % (
            lab["hits"], len(res["rows"]), res["to"].upper(), lab["months"], lab["precision"])
    else:
        labelline = "Later listings are not marked for this cutoff."
    payload = {"rows": [{"rank": r["rank"], "id": r["id"], "score": r["score"], "later": r["later"], "features": r["features"],
                         "contributions": r["contributions"], "drivers": r["drivers"]} for r in res["rows"]]}
    data = json.dumps(payload, ensure_ascii=True, separators=(",", ":")).replace("</", "<\\/")
    e = html.escape
    return PAGE % {
        "pair": e(res["backtest"]["pair"]), "cutoff": e(res["cutoff"]), "from": e(res["from"].upper()), "to": e(res["to"].upper()),
        "backtest": e("\n".join(backtest_lines(res["backtest"]))), "btclass": " nobt" if res["backtest"].get("placeholder") else "",
        "note": e(NOTE), "inputs": e(res["inputs_line"]), "methodline": e(res.get("method_line") or ""),
        "method": e(res["method_used"]), "labelline": e(labelline),
        "empty": "" if res["rows"] else "<p>%s</p>" % e(res.get("empty_message") or "No candidates at this cutoff."),
        "data": data}
