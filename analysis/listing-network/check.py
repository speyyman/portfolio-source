"""Checks for the listing network page and its tool. Run from this folder: python -I check.py

Fails on any disagreement between protocol.json, final.json, model.json, ranked.json, summary.json, edges.json,
the tool (review.py), the plates and the page. Parts that need a file that is absent are skipped with a line that says so."""
import hashlib
import json
import re
import shlex
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = HERE.parents[1]
PAGE = SITE / "src" / "content" / "work" / "listing-network.mdx"
PUBLIC = SITE / "public" / "work" / "listing-network"
LAG_RAW = HERE.parent / "sanctions-lag" / "raw"
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import plate_kit  # noqa: E402
import model  # noqa: E402

check = plate_kit.Checks(HERE)
O = check.out
final, summary, ranked, mdl, protocol, edges_out = (O[n] for n in ("final", "summary", "ranked", "model", "protocol", "edges"))
PAIRS = ("us-eu", "us-uk")
CUTS = [w[0] for w in protocol["final_windows"]]
KS = ("20", "25", "50")
NOTE = "A ranking for review. It is not a finding about any organisation."
EPS = 1e-9


def skip(label):
    print("SKIP " + label)


def run_tool(*args, fmt="json"):
    """Runs review.py with python -I against the real out/ files. -> (exit code, stdout bytes, stderr text)."""
    cmd = [sys.executable, "-I", str(HERE / "review.py"), *args, "--format", fmt]
    p = subprocess.run(cmd, cwd=HERE, capture_output=True)
    return p.returncode, p.stdout, p.stderr.decode("utf-8", "replace")


def tool_args(a, b, cutoff, k, *extra):
    return ["--from", a, "--to", b, "--cutoff", cutoff, "--k", str(k), "--model", str(HERE / "out" / "model.json"),
            "--final", str(HERE / "out" / "final.json"), *extra]


def tool_json(a, b, cutoff, k, *extra):
    code, out, err = run_tool(*tool_args(a, b, cutoff, k, *extra))
    if code != 0:
        raise RuntimeError(f"review.py {a}-{b} {cutoff} exited {code}: {err.strip()}")
    return json.loads(out.decode("utf-8"), object_pairs_hook=lambda p: dict(p)), out


def git(*args):
    try:
        p = subprocess.run(["git", *args], cwd=HERE, capture_output=True)
    except OSError:
        return None
    return p.stdout if p.returncode == 0 else None


# ---- raw files and the graph file

check.checksums()
raw_present = all((LAG_RAW / f).exists() for f in ("us.xml", "uk.xml", "eu.csv")) and (HERE / "raw").is_dir()
if raw_present:
    import graph
    check(json.loads(json.dumps(graph.build())) == edges_out,
          "out/edges.json rebuilds from the raw lists and the raw GLEIF files and compares equal")
else:
    skip("edges.json rebuild: raw files are absent")
nodes = {n["ofac_id"]: n for n in edges_out["nodes"] if n["ofac_id"]}
listed = {i for i, n in nodes.items() if n["listed_us"]}
check(len(listed) == edges_out["summary"]["listed_organisations"] and all(n["key"].startswith("ofac:") for n in nodes.values()),
      "every ranked node in the graph file traces to an OFAC Entity record")

# ---- protocol, hashes, git order

body = {k: v for k, v in protocol.items() if k != "protocol_hash"}
want = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
check(want == protocol["protocol_hash"], "protocol.json holds the hash of its own content")
check(protocol["protocol_hash"] == final["protocol_hash"], "protocol.json hash equals the hash recorded in final.json")
check(all(O[n]["protocol_hash"] == final["protocol_hash"] for n in ("model", "summary", "ranked")),
      "model.json, summary.json and ranked.json record the same protocol hash")
check(hashlib.sha256((HERE / "out" / "edges.json").read_bytes()).hexdigest() == protocol["data"]["edges_sha256"],
      "edges.json is the file the protocol was fixed against")
first = git("log", "--diff-filter=A", "--format=%H", "--", "./out/final.json")
if first is None:
    print("WARN git is unavailable or this is not a repository: protocol order check skipped")
elif not first.split():
    print("WARN out/final.json is not committed yet: protocol order check skipped")
else:
    commit = first.decode().split()[-1]
    before = git("show", f"{commit}^:./out/protocol.json")
    check(before is not None, "protocol.json was committed before the commit that added final.json")
    if before is not None:
        now = (HERE / "out" / "protocol.json").read_bytes()
        check(before.replace(b"\r\n", b"\n") == now.replace(b"\r\n", b"\n"),
              "protocol.json is unchanged since the commit that precedes final.json")

# ---- verdicts re-derived from the intervals

for p, fp in final["pairs"].items():
    pos = sum(w["positives"] for w in fp["per_window"])
    check(pos == fp["positives"], f"{p}: positives equal the sum over both final windows")
    d = fp["difference"]["20"]
    derived = "too_few_positives" if pos < protocol["minimum_positives"] else ("beat" if d["lo"] is not None and d["lo"] > 0 else "did_not_beat")
    check(derived == fp["verdict"], f"{p}: the success rule applied to the stored interval gives the stored verdict ({derived})")
    if pos < protocol["minimum_positives"]:
        check(fp["verdict"] == "too_few_positives", f"{p}: fewer than 20 positives means too_few_positives")
    ls = fp["label_sensitivity"]
    lpos = sum(w["positives_loose"] for w in fp["per_window"])
    lderived = "too_few_positives" if lpos < protocol["minimum_positives"] else ("beat" if ls["difference_at_20"]["lo"] > 0 else "did_not_beat")
    check(lpos == ls["positives_loose"] and lderived == ls["verdict"], f"{p}: the loose-label verdict is re-derived the same way")
    check(summary["final"][p]["verdict"] == fp["verdict"] and summary["verdict_phrase"][p] ==
          ("did not beat the baseline" if fp["verdict"] == "did_not_beat" else summary["verdict_phrase"][p]),
          f"{p}: summary.json agrees on the verdict and its phrase")

# ---- summary.json numbers equal final.json

for p, sp in summary["final"].items():
    fp = final["pairs"][p]
    same = all(sp[k] == fp[k] for k in ("verdict", "best_rule", "positives", "candidates", "auc", "auc_difference", "label_sensitivity"))
    same = same and sp["precision_at_20"] == fp["precision_at"]["20"] and sp["difference_at_20"] == fp["difference"]["20"]
    same = same and all(sp["later_listings_in_top_20"][m] == round(fp["methods"][m]["20"]["value"] * 2 * 20) for m in fp["methods"])
    check(same, f"{p}: summary.json numbers equal final.json")
check(summary["headline_pair"] == final["headline_pair"] and summary["bootstrap"] == final["bootstrap"], "summary.json agrees on the headline pair and the bootstrap")
for p in final["pairs"]:
    pa = final["pairs"][p]["precision_at"]
    check(all(abs(pa[k]["model"]["value"] - final["pairs"][p]["methods"]["model"][k]["value"]) < EPS and
              abs(pa[k]["rule"]["value"] - final["pairs"][p]["methods"][final["pairs"][p]["best_rule"]][k]["value"]) < EPS
              for k in pa), f"{p}: precision_at agrees with the per-method table in final.json")

# ---- final.json precision recomputed from ranked.json and the graph file's dates

def to_dates(pair):
    if pair == "us-eu":
        return {i: n["eu_date"] for i, n in nodes.items()}
    if pair == "us-uk":
        return {i: n["uk_date"] for i, n in nodes.items()}
    return {i: min([d for d in (n["uk_date"], n["eu_date"]) if d] or [None]) for i, n in nodes.items()}


def recompute(entries, pair):
    """{k: pooled precision} from the ranked rows of the two final windows for one pair."""
    dates, hits = to_dates(pair), {k: 0 for k in KS}
    for e in entries:
        flags = model.later_flags([r["id"] for r in e["rows"]], dates, e["cutoff"])
        for k in KS:
            hits[k] += sum(flags[r["id"]] for r in e["rows"][: int(k)])
    return {k: hits[k] / (len(entries) * int(k)) for k in KS}


def groups():
    for p in PAIRS:
        yield p, [e for e in ranked["rankings"] if e["pair"] == p]
    yield ranked["headline"]["rankings"][0]["pair"], ranked["headline"]["rankings"]


for p, entries in groups():
    check(sorted(e["cutoff"] for e in entries) == sorted(CUTS), f"{p}: ranked.json holds one ranking for each final window")
    used = {e["method_used"] for e in entries}
    check(len(used) == 1, f"{p}: one ordering is used in both windows")
    fp = final["pairs"][p]
    key = "model" if used == {"model"} else "rule"
    if key == "rule":
        check(used == {fp["best_rule"]} and fp["verdict"] == "did_not_beat", f"{p}: ranked.json uses the best simple rule only where the model did not beat it")
    got = recompute(entries, p)
    check(all(abs(got[k] - fp["precision_at"][k][key]["value"]) < EPS for k in KS),
          f"{p}: precision at 20, 25 and 50 recomputed from ranked.json equals final.json ({key})")
    check(all(len({r["id"] for r in e["rows"]}) == len(e["rows"]) and {r["id"] for r in e["rows"]} <= listed for e in entries),
          f"{p}: every ranked row is a distinct organisation on the US list")

# ---- the tool: backtest block, ranking, rule fallback, determinism

out_bytes = {}
for p in PAIRS:
    a, b = p.split("-")
    fp = final["pairs"][p]
    for e in [x for x in ranked["rankings"] if x["pair"] == p]:
        res, raw_out = tool_json(a, b, e["cutoff"], e["k"])
        out_bytes[(p, e["cutoff"])] = raw_out
        check(next(iter(res)) == "backtest", f"{p} {e['cutoff']}: tool output starts with the backtest block")
        bt = res["backtest"]
        same = all(bt[k] == fp[k] for k in ("verdict", "best_rule", "positives", "candidates", "base_rate", "windows", "precision_at"))
        check(same, f"{p} {e['cutoff']}: backtest block numbers equal final.json")
        check(res["note"] == NOTE and res["tool"] == "listnet", f"{p} {e['cutoff']}: tool output carries the fixed note")
        rows = [{"rank": r["rank"], "id": r["id"], "score": r["score"]} for r in res["rows"]]
        check(rows == e["rows"] and res["method_used"] == e["method_used"], f"{p} {e['cutoff']}: tool ranking equals ranked.json")
        if fp["verdict"] == "did_not_beat":
            rule, _ = tool_json(a, b, e["cutoff"], e["k"], "--method", fp["best_rule"])
            check([r["id"] for r in res["rows"]] == [r["id"] for r in rule["rows"]] and res["method_used"] == fp["best_rule"] and res["method_line"],
                  f"{p} {e['cutoff']}: the model lost, so the tool ranks by {fp['best_rule']} and says so")
        check(all(r["id"] in listed and set(r) <= {"rank", "id", "score", "logit", "features", "contributions", "drivers", "later"} and
                  all(d["id"] in nodes for d in r["drivers"]) for r in res["rows"]),
              f"{p} {e['cutoff']}: rows hold IDs and numbers only and every ID is an organisation on the US list")
p0 = PAIRS[0]
again = run_tool(*tool_args("us", "eu", CUTS[0], 50))[1]
check(again == out_bytes[(p0, CUTS[0])], "the tool run twice gives identical bytes")
table = run_tool(*tool_args("us", "uk", CUTS[0], 20), fmt="table")[1].decode("utf-8").lstrip().lower()
check("backtest" in table.splitlines()[0] or "backtest" in table[:400], "the table output also starts with the backtest block")
html = run_tool(*tool_args("us", "eu", CUTS[0], 20), fmt="html")[1].decode("utf-8")
check(html.startswith("<") and not re.search(r"https?:", html), "the html output is one file with no web address")

# ---- the network plate matches the tool

if (PUBLIC / "network.json").exists():
    net = json.loads((PUBLIC / "network.json").read_text(encoding="utf-8"))
    bad = []
    for v in net["views"]:
        if v["pair"] not in PAIRS or v["cutoff"] not in CUTS:
            continue
        a, b = v["pair"].split("-")
        res, _ = tool_json(a, b, v["cutoff"], 25, "--method", v["method"])
        cands = [n for n in v["nodes"] if n["kind"] == "candidate"]
        rows = res["rows"]
        ok = [(n["id"], n["rank"], n["score"]) for n in cands] == [(r["id"], r["rank"], r["score"]) for r in rows[: len(cands)]]
        ok = ok and all(all(abs(n["features"][f] - r["features"][f]) < EPS for f in n["features"]) for n, r in zip(cands, rows))
        if not ok:
            bad.append((v["pair"], v["cutoff"], v["method"]))
    check(not bad, f"network.json views for the final windows equal the tool's output (differences: {bad})")
else:
    skip("network.json is absent")

# ---- no organisation names in any output

def names_from_us():
    names = set()
    for _, el in ET.iterparse(LAG_RAW / "us.xml", events=("end",)):
        tag = el.tag.split("}")[-1]
        if tag != "entity":
            continue
        ns = el.tag[: -len(tag)]
        if (el.findtext(f"{ns}generalInfo/{ns}entityType") or "") == "Entity":
            for t in el.iter(f"{ns}formattedFullName"):
                names.add(norm(t.text or ""))
        el.clear()
    return {n for n in names if len(n) >= 6}


def norm(s):
    return " ".join(re.sub(r"[^\w]+", " ", s.casefold()).split())


def strings(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield str(k)
            yield from strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from strings(v)
    elif isinstance(obj, str):
        yield obj


def find_names(texts, names, longest):
    hits = set()
    for t in texts:
        w = norm(t).split()
        if " ".join(w) in names:
            hits.add(" ".join(w))
        for i in range(len(w)):
            for j in range(i + 1, min(len(w), i + longest) + 1):
                inside = " ".join(w[i:j])
                if len(inside) >= 12 and inside in names:  # short names inside sentences are ordinary words ("the base")
                    hits.add(inside)
    return hits


files = sorted((HERE / "out").glob("*.json")) + sorted((HERE / "out").glob("*.svg")) + sorted(PUBLIC.glob("*.json")) + sorted(PUBLIC.glob("*.svg"))
if (LAG_RAW / "us.xml").exists():
    names = names_from_us()
    longest = max(len(n.split()) for n in names)
    pools = []
    for f in files:
        txt = f.read_text(encoding="utf-8")
        pools.append((f.name, list(strings(json.loads(txt))) if f.suffix == ".json" else re.findall(r">([^<]+)<", txt)))
    pools.append(("tool html output", re.findall(r">([^<]+)<", html)))
    pools.append(("tool json output", list(strings(json.loads(out_bytes[(p0, CUTS[0])].decode("utf-8"))))))
    bad = {n: sorted(find_names(t, names, longest)) for n, t in pools}
    bad = {n: h for n, h in bad.items() if h}
    check(not bad, f"no organisation name from the US list appears in {len(pools)} outputs and plates (found: {bad})")
else:
    skip("organisation name scan: ../sanctions-lag/raw/us.xml is absent")

# ---- neo4j wording

parity = summary.get("neo4j_parity")
print(f"INFO summary.neo4j_parity = {parity!r}")

# ---- unit tests

tests = subprocess.run([sys.executable, "-I", "-m", "unittest", "discover", "-s", "tests"], cwd=HERE, capture_output=True, text=True)
check(tests.returncode == 0, "unit tests pass (python -I -m unittest discover -s tests)" + ("" if tests.returncode == 0 else ": " + tests.stderr[-600:]))

# ---- banned words in the analysis files and the page

BANNED_ANY_CASE = [r"Cl" + r"aude", r"Anth" + r"ropic", r"artificial\s+intelli" + r"gence", r"LL" + r"Ms?", r"language\s+" + r"models?",
                   r"assis" + r"tants?", r"Co" + r"pilot", r"G" + r"PT", r"age" + r"nts?"]
BANNED_CASE = [r"A" + r"I"]
rx_any = re.compile(r"(?<![\w])(?:" + "|".join(BANNED_ANY_CASE) + r")(?![\w])", re.I)
rx_case = re.compile(r"(?<![\w])(?:" + "|".join(BANNED_CASE) + r")(?![\w])")
scan = [p for p in HERE.rglob("*") if p.is_file() and p.suffix in {".py", ".md", ".txt", ".cypher", ".json", ".svg", ".html"}
        and not {"raw", "__pycache__"} & set(p.relative_to(HERE).parts)]
scan += sorted(PUBLIC.glob("*"))
if PAGE.exists():
    scan.append(PAGE)
found = {}
for f in scan:
    text = f.read_text(encoding="utf-8", errors="replace")
    m = {x.group(0) for x in rx_any.finditer(text)} | {x.group(0) for x in rx_case.finditer(text)}
    if m:
        found[str(f.relative_to(SITE))] = sorted(m)
check(not found, f"no banned words in {len(scan)} analysis, plate and page files (found: {found})")

# ---- the page

if not PAGE.exists():
    print(f"SKIP PAGE NOT WRITTEN YET: {PAGE.relative_to(SITE)} does not exist, so the page checks did not run")
else:
    md = PAGE.read_text(encoding="utf-8")
    # The page shows stored values rounded to 2 to 4 decimals. A rounded copy of an output value counts as coming from the outputs.
    floats = [v for v in plate_kit.values([x for k, x in O.items() if k != "provenance"]) if v != int(v)]
    rounded = {round(v, d) for v in floats for d in (2, 3, 4)}
    check.page(PAGE, extra=tuple(rounded), also=("sanctions-lag",))
    front = md.split("---")[1] if md.startswith("---") else ""
    check(not re.search(r"(?m)^updated\s*:", front), "the page frontmatter has no updated field")
    phrase = "did not beat the baseline"
    verdict = final["pairs"][final["headline_pair"]]["verdict"]
    check((phrase in md) == (verdict == "did_not_beat"),
          f"the page says '{phrase}' exactly when the headline verdict is did_not_beat (verdict: {verdict})")
    if re.search(r"built in neo4j", md, re.I):
        check(parity is True, "the page says 'built in Neo4j' only because neo4j_parity is true in summary.json")
    else:
        check(True, "the page does not claim 'built in Neo4j'" + ("" if parity else " (neo4j_parity is not true)"))
    if parity is not True and re.search(r"neo4j", md, re.I):
        print("INFO the page mentions Neo4j while neo4j_parity is not true: read those sentences")
    # What already exists
    sec = re.search(r"(?ms)^#{2,3}\s+What already exists\s*\n(.*?)(?=^#{1,3}\s|\Z)", md)
    check(sec is not None, "the page has a 'What already exists' section")
    if sec:
        items, cur = [], None
        for line in sec.group(1).splitlines():
            if re.match(r"\s*(?:[-*]|\d+[.)])\s+", line):
                cur = [line]
                items.append(cur)
            elif cur is not None and line.strip():
                cur.append(line)
            elif not line.strip():
                cur = None
        items = [" ".join(i) for i in items]
        check(bool(items), "the 'What already exists' section holds a list")
        intro = " ".join(l for l in sec.group(1).splitlines() if not re.match(r"\s*(?:[-*]|\d+[.)])\s+", l))
        for it in items:
            # A claim may carry its link and date itself, or point to a numbered line under Sources (href="#s9") that does.
            refs = re.findall(r'href="#(s\d+)"', it)
            lines = [l for r in refs for l in md.split("\n## Sources")[-1].splitlines() if f'id="{r}"' in l]
            text = " ".join([it, *lines])
            ok = len(lines) == len(refs) and re.search(r"https?://", text) and re.search(r"accessed", text + " " + intro, re.I) \
                and re.search(r"15 December 2026|2026-12-15", text + " " + intro)
            check(bool(ok), f"'What already exists' item has a source link and an access date: {it[:70]}")
    # Example block
    blk = re.search(r"(?ms)^```listnet-example[^\n]*\n(.*?)^```", md)
    check(blk is not None, "the page has a fenced block labelled listnet-example")
    if blk:
        lines = blk.group(1).rstrip("\n").splitlines()
        cmd = next((i for i, l in enumerate(lines) if "review.py" in l), None)
        if cmd is not None:
            line, shown = lines[cmd], [l.rstrip() for l in lines[cmd + 1:]]
        else:  # the command sits in the fenced block just before the output block
            before = [c for c in re.findall(r"(?ms)^```[^\n]*\n(.*?)^```", md[: blk.start()]) if "review.py" in c]
            line = next((l for l in before[-1].splitlines() if "review.py" in l), None) if before else None
            shown = [l.rstrip() for l in lines]
        check(line is not None, "the example output has a review.py command above it")
        if line is not None:
            parts = shlex.split(re.sub(r"^\s*(?:\$|PS>|>)\s*", "", line))
            args = parts[next(i for i, x in enumerate(parts) if x.endswith("review.py")) + 1:]
            if "--model" not in args:
                args += ["--model", str(HERE / "out" / "model.json")]
            if "--final" not in args:
                args += ["--final", str(HERE / "out" / "final.json")]
            proc = subprocess.run([sys.executable, "-I", str(HERE / "review.py"), *args], cwd=HERE, capture_output=True)
            real = [l.rstrip() for l in proc.stdout.decode("utf-8").splitlines()]
            check(proc.returncode == 0 and bool(shown) and real[: len(shown)] == shown,
                  "the page's example output equals the first lines of the tool's real output for the stated command"
                  + ("" if proc.returncode == 0 else ": " + proc.stderr.decode("utf-8", "replace").strip()))

check.done()
