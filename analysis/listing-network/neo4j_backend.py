"""Neo4j backend for the listing network: load out/edges.json, compute the features in the database.

The standard library path (graph.py and features.py) is the reference. This module computes the same
feature table with Cypher and the Neo4j Graph Data Science (GDS) library, so the two can be compared.

Needs the Neo4j Python driver (requirements.txt) and a running Neo4j with the GDS plugin. The driver is
imported only when a connection is opened, so importing this module costs nothing and works without it.

Settings come from environment variables:
  NEO4J_PASSWORD   required, never read from a file
  NEO4J_URI        default bolt://localhost:7687
  NEO4J_USER       default neo4j
  NEO4J_DATABASE   default neo4j

Run:  python -I neo4j_backend.py info | schema | load | test
Nothing here runs unless you call it. If the database does not answer, every command stops with one line.
"""
import datetime
import json
import math
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCHEMA = HERE / "cypher" / "schema.cypher"
FEATURES = HERE / "cypher" / "features.cypher"
EDGES = HERE / "out" / "edges.json"

DEFAULT_URI = "bolt://localhost:7687"
RANDOM_SEED = 20261215          # same seed as the bootstrap in the plan
MIN_CANDIDATE_US_DATE = "2022-02-24"
FASTRP_DIM = 64
BATCH = 1000
DAMPING = 0.85
# GDS gives each restart node a base score of (1 - d). The Python path gives (1 - d) / (number of
# restart nodes). Dividing by the number of restart nodes makes the two agree, if GDS works as
# described. test() checks this on the fixture and fails with a message if it does not.
PPR_DIVIDE_BY_SOURCES = True

OFAC_TYPES = ("OWNED_BY", "SUPPORTS", "ACTS_FOR", "LINKED")   # fixed list, safe to put in a query


class BackendUnavailable(RuntimeError):
    """The database, the driver or the password is missing. The message is one line."""


# --------------------------------------------------------------------------- connection

def _driver_module():
    try:
        import neo4j  # imported here on purpose, so the module imports without the driver
    except ImportError:
        raise BackendUnavailable("The neo4j driver is not installed. Run: pip install -r requirements.txt") from None
    return neo4j


class Backend:
    """One connection. Use as a context manager: with Backend() as db: ..."""

    def __init__(self, uri=None, user=None, database=None):
        self.uri = uri or os.environ.get("NEO4J_URI") or DEFAULT_URI
        self.user = user or os.environ.get("NEO4J_USER") or "neo4j"
        self.database = database or os.environ.get("NEO4J_DATABASE") or "neo4j"
        password = os.environ.get("NEO4J_PASSWORD")
        if not password:
            raise BackendUnavailable("NEO4J_PASSWORD is not set. Set it in the environment, not in a file.")
        neo4j = _driver_module()
        self.driver = neo4j.GraphDatabase.driver(self.uri, auth=(self.user, password))
        try:
            self.driver.verify_connectivity()
        except Exception as e:  # driver errors differ by cause, the message below covers all of them
            self.driver.close()
            kind = type(e).__name__
            if kind == "AuthError":
                raise BackendUnavailable(f"Neo4j at {self.uri} refused the login for user {self.user}.") from None
            raise BackendUnavailable(f"Neo4j did not answer at {self.uri} ({kind}). Start the database and try again.") from None

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def close(self):
        self.driver.close()

    def run(self, query, **params):
        """Run one query and return the rows as a list of dicts."""
        records, _summary, _keys = self.driver.execute_query(query, parameters_=params, database_=self.database)
        return [r.data() for r in records]

    def run_script(self, text):
        """Run statements separated by semicolons at the end of a line."""
        for statement in split_statements(text):
            self.run(statement)

    # ----------------------------------------------------------------------- versions

    def versions(self):
        """Server and GDS versions, for out/summary.json."""
        comp = self.run("CALL dbms.components() YIELD name, versions, edition RETURN name, versions, edition")
        server = next((c for c in comp if c["name"] == "Neo4j Kernel"), comp[0] if comp else {})
        out = {"neo4j": (server.get("versions") or [None])[0], "edition": server.get("edition")}
        try:
            out["gds"] = self.run("RETURN gds.version() AS v")[0]["v"]
        except Exception as e:
            raise BackendUnavailable(f"The Graph Data Science plugin is not available ({type(e).__name__}).") from None
        return out


def split_statements(text):
    """Drop // comment lines, then split on a semicolon that ends a line."""
    kept = [ln for ln in text.splitlines() if not ln.lstrip().startswith("//")]
    out, current = [], []
    for ln in kept:
        current.append(ln)
        if ln.rstrip().endswith(";"):
            out.append("\n".join(current).strip().rstrip(";").strip())
            current = []
    tail = "\n".join(current).strip()
    if tail:
        out.append(tail)
    return [s for s in out if s]


def query_blocks(path=FEATURES):
    """{name: query} from cypher/features.cypher."""
    blocks, name, lines = {}, None, []
    for ln in Path(path).read_text(encoding="utf-8").splitlines():
        if ln.startswith("// @name "):
            if name:
                blocks[name] = "\n".join(lines).strip().rstrip(";").strip()
            name, lines = ln[len("// @name "):].strip(), []
        elif name and not ln.lstrip().startswith("//"):
            lines.append(ln)
    if name:
        blocks[name] = "\n".join(lines).strip().rstrip(";").strip()
    return blocks


# --------------------------------------------------------------------------- schema and load

def apply_schema(db):
    db.run_script(Path(SCHEMA).read_text(encoding="utf-8"))


def clear(db):
    """Delete this project's nodes only (labels Org, Address, Action, Programme), in batches."""
    for label in ("Org", "Address", "Action", "Programme"):
        while db.run(f"MATCH (n:{label}) WITH n LIMIT 5000 DETACH DELETE n RETURN count(*) AS c")[0]["c"]:
            pass


def _batches(rows, size=BATCH):
    for i in range(0, len(rows), size):
        yield rows[i:i + size]


def _read_graph(graph):
    if isinstance(graph, (str, Path)):
        graph = json.loads(Path(graph).read_text(encoding="utf-8"))
    if graph.get("format") != 1:
        raise ValueError("edges.json format is not 1, see README.md")
    return graph


def load_graph(db, graph=EDGES, reset=False):
    """Write nodes and edges from the edges.json format (README.md) in UNWIND batches.
    reset=True first deletes this project's nodes. Without it, rows are merged, so a second load is safe.
    Returns counts of what was sent."""
    g = _read_graph(graph)
    apply_schema(db)
    if reset:
        clear(db)
    nodes = [{"key": n["key"], "ofac_id": n["ofac_id"], "inn": n["inn"], "lei": n["lei"], "country": n["country"],
              "programmes": n["programmes"], "listed_us": n["listed_us"], "us_date": n["us_date"],
              "uk_date": n["uk_date"], "eu_date": n["eu_date"]} for n in g["nodes"]]
    send = lambda query, rows: [db.run(query, rows=b) for b in _batches(rows)]
    send("""UNWIND $rows AS row
            MERGE (o:Org {key: row.key})
            SET o.ofac_id = row.ofac_id, o.inn = row.inn, o.lei = row.lei, o.country = row.country,
                o.programmes = row.programmes, o.listed_us = row.listed_us,
                o.us_date = date(row.us_date), o.uk_date = date(row.uk_date), o.eu_date = date(row.eu_date)""", nodes)
    # The action node is the US publication date. Programme nodes come from the programme list.
    send("""UNWIND $rows AS row
            MATCH (o:Org {key: row.key})
            MERGE (x:Action {date: date(row.us_date)})
            MERGE (o)-[:IN_ACTION]->(x)""", [{"key": n["key"], "us_date": n["us_date"]} for n in nodes if n["us_date"]])
    send("""UNWIND $rows AS row
            MATCH (o:Org {key: row.key})
            MERGE (p:Programme {code: row.code})
            MERGE (o)-[:UNDER]->(p)""", [{"key": n["key"], "code": c} for n in nodes for c in n["programmes"]])
    send("""UNWIND $rows AS row
            MERGE (a:Address {key: row.key})
            SET a.country = row.country""", g["addresses"])
    edges = g["edges"]
    for t in OFAC_TYPES:
        rows = [{"src": e["src"], "dst": e["dst"], "ofac_type": e.get("ofac_type")} for e in edges if e["type"] == t]
        send(f"""UNWIND $rows AS row
                 MATCH (a:Org {{key: row.src}})
                 MATCH (b:Org {{key: row.dst}})
                 MERGE (a)-[r:{t}]->(b)
                 SET r.source = 'OFAC', r.ofac_type = row.ofac_type""", rows)
    send("""UNWIND $rows AS row
            MATCH (a:Org {key: row.src})
            MATCH (b:Org {key: row.dst})
            MERGE (a)-[r:CONSOLIDATED_BY {kind: row.kind}]->(b)
            SET r.source = 'GLEIF'""",
         [{"src": e["src"], "dst": e["dst"], "kind": e["kind"]} for e in edges if e["type"] == "CONSOLIDATED_BY"])
    send("""UNWIND $rows AS row
            MATCH (a:Org {key: row.src})
            MATCH (d:Address {key: row.dst})
            MERGE (a)-[:AT]->(d)""",
         [{"src": e["src"], "dst": e["dst"]} for e in edges if e["type"] == "AT"])
    return {"nodes": len(nodes), "addresses": len(g["addresses"]), "edges": len(edges)}


# --------------------------------------------------------------------------- features

def _ofac_id(key):
    return key.split(":", 1)[1] if ":" in key else key


def at_cutoff(db, cutoff, extras=False, min_us_date=MIN_CANDIDATE_US_DATE, seed=RANDOM_SEED, dim=FASTRP_DIM,
              only_candidates=True):
    """Feature table as of one cutoff, same shape as features.at_cutoff in features.py:
    {"cutoff", "seeds": [ids], "candidates": [ids], "features": {id: {...}}, "counts": {...}}.
    The keys of "features" are organisation ids (ofac_id). As in features.py, only candidates get a row and
    flags are 0 or 1. only_candidates=False gives a row for every listed organisation present at the cutoff.
    extras=True adds "extras": {id: {"leiden_community", "leiden_seed_share", "fastrp": [...]}}, which the
    Python path does not have. The in-memory graph is dropped before returning, also after an error."""
    q = query_blocks()
    base = {"cut": cutoff}
    seeds = [r["key"] for r in db.run(q["seeds"], **base)]
    candidates = [r["key"] for r in db.run(q["candidates"], min_us_date=min_us_date, **base)]
    par = dict(base, seeds=seeds)

    feats = {}
    for r in db.run(q["nongraph"], **base):
        feats[r["key"]] = {"ofac_id": r["ofac_id"], "days_since_us": r["days_since_us"], "n_programmes": r["n_programmes"],
                           "has_lei": r["has_lei"], "batch_mate": False, "action_size": 0, "degree": 0, "seed_nbrs_1": 0,
                           "seed_nbrs_2": 0, "ppr": 0.0, "adamic_adar": 0.0, "addr_shares_seed": False,
                           "addr_shares_any": False, "gleif_seed": False, "wcc_has_seed": False, "wcc_size": 1}

    def fill(rows, fields):
        for r in rows:
            if r["key"] in feats:
                for f in fields:
                    feats[r["key"]][f] = r[f]

    fill(db.run(q["actions"], **par), ["action_size", "batch_mate"])
    fill(db.run(q["degree_seeds"], **par), ["degree", "seed_nbrs_1", "seed_nbrs_2"])
    fill(db.run(q["adamic_adar"], **par), ["adamic_adar"])
    fill(db.run(q["addresses"], **par), ["addr_shares_any", "addr_shares_seed"])
    for r in db.run(q["gleif_seed"], **par):
        if r["key"] in feats:
            feats[r["key"]]["gleif_seed"] = True
    sources = [k for k in seeds if k in feats and feats[k]["degree"] > 0]
    gname = "listing_" + cutoff.replace("-", "")
    extra = {}
    try:
        db.run(q["drop"], graph=gname)                         # clear a leftover from an earlier failed run
        db.run(q["project"], graph=gname, **base)
        fill(db.run(q["wcc"], graph=gname, seeds=seeds), ["wcc_size", "wcc_has_seed"])
        if sources:                                            # an empty list would mean ordinary PageRank
            scale = len(sources) if PPR_DIVIDE_BY_SOURCES else 1
            for r in db.run(q["ppr"], graph=gname, sources=sources):
                if r["key"] in feats:
                    feats[r["key"]]["ppr"] = r["score"] / scale
        if extras:
            for r in db.run(q["leiden"], graph=gname, seeds=seeds, seed=seed):
                if r["key"] in feats:
                    extra.setdefault(r["key"], {}).update(leiden_community=r["community"], leiden_seed_share=r["seed_share"])
            for r in db.run(q["fastrp"], graph=gname, seed=seed, dim=dim):
                if r["key"] in feats:
                    extra.setdefault(r["key"], {})["fastrp"] = r["embedding"]
    finally:
        db.run(q["drop"], graph=gname)

    flags = ("batch_mate", "has_lei", "addr_shares_seed", "addr_shares_any", "gleif_seed", "wcc_has_seed")
    by_id = {k: {f: (int(v) if f in flags else v) for f, v in d.items() if f != "ofac_id"} for k, d in feats.items()}
    ids = {k: feats[k]["ofac_id"] for k in feats}
    shown = sorted(feats) if not only_candidates else sorted(k for k in candidates if k in feats)
    out = {"cutoff": cutoff,
           "seeds": sorted(ids[k] for k in seeds if k in ids),
           "candidates": sorted(ids[k] for k in candidates if k in ids),
           "features": {ids[k]: by_id[k] for k in sorted(shown, key=lambda x: ids[x])},
           "counts": {"present": len(feats), "seeds": len(seeds), "candidates": len(candidates)}}
    if extras:
        out["extras"] = {ids[k]: extra[k] for k in sorted(extra) if k in ids}
    return out


def parity(neo, py, tol=1e-6):
    """Compare two feature tables (this module's and features.py's). Returns (ok, list of differences).
    Only organisations and feature names present in both are compared. Seeds and candidates must match.
    Neo4j and Python add terms in a different order, so floats are compared with a tolerance, not exactly."""
    diffs = []
    for part in ("seeds", "candidates"):
        a, b = set(neo[part]), set(py[part])
        if a != b:
            diffs.append(f"{part}: only in neo4j {sorted(a - b)[:5]}, only in python {sorted(b - a)[:5]}")
    ids = sorted(set(neo["features"]) & set(py["features"]))
    for i in ids:
        for name, a in neo["features"][i].items():
            if name not in py["features"][i]:
                continue
            b = py["features"][i][name]
            same = abs(float(a) - float(b)) <= tol
            if not same:
                diffs.append(f"{i}.{name}: neo4j {a!r}, python {b!r}")
    return (not diffs), diffs


# --------------------------------------------------------------------------- self test

def _fixture():
    """Five made-up organisations in the edges.json format. Not real, never exported.
    A is a seed (UK date 1999-02-01). B is in the same action as A. C is linked to B. D shares an address
    with A and has no link. E is listed after the test cutoff and linked to C."""
    node = lambda k, us, uk=None: {"key": f"fixture:{k}", "ofac_id": f"fixture-{k}", "inn": [f"FIX-{k}"], "lei": None,
                                   "country": "Fixtureland", "us_date": us, "uk_date": uk, "eu_date": None,
                                   "programmes": ["FIXTURE-PROG"], "listed_us": True}
    return {"format": 1,
            "nodes": [node("A", "1999-01-01", "1999-02-01"), node("B", "1999-01-01"), node("C", "1999-02-10"),
                      node("D", "1999-03-01"), node("E", "1999-06-01")],
            "addresses": [{"key": "fixture:addr1", "country": "Fixtureland"}],
            "edges": [{"type": "OWNED_BY", "src": "fixture:B", "dst": "fixture:A"},
                      {"type": "SUPPORTS", "src": "fixture:C", "dst": "fixture:B"},
                      {"type": "ACTS_FOR", "src": "fixture:E", "dst": "fixture:C"},
                      {"type": "AT", "src": "fixture:A", "dst": "fixture:addr1"},
                      {"type": "AT", "src": "fixture:D", "dst": "fixture:addr1"}]}


def _remove_fixture(db):
    db.run("MATCH (o:Org) WHERE o.key STARTS WITH 'fixture:' DETACH DELETE o")
    db.run("MATCH (a:Address) WHERE a.key STARTS WITH 'fixture:' DETACH DELETE a")
    db.run("MATCH (p:Programme) WHERE p.code STARTS WITH 'FIXTURE' DETACH DELETE p")
    db.run("MATCH (x:Action) WHERE x.date < date('2000-01-01') AND NOT (x)--() DETACH DELETE x")


def _reference_ppr(adj, sources, d=DAMPING, iters=500):
    """Personalised PageRank as README.md defines it: r = (1-d)*s + d*P*r, s uniform over the sources."""
    r = {k: 0.0 for k in adj}
    s = {k: (1.0 / len(sources) if k in sources else 0.0) for k in adj}
    for _ in range(iters):
        r = {v: (1 - d) * s[v] + d * sum(r[u] / len(adj[u]) for u in adj[v]) for v in adj}
    return r


def test(db=None):
    """Load the five-node fixture, compute features at 1999-05-01 and 1999-12-31, compare with values worked
    out by hand, and remove the fixture. Needs a running Neo4j with GDS. Returns True or raises AssertionError."""
    own = db is None
    db = db or Backend()
    try:
        db.versions()                                   # fails early if GDS is missing
        _remove_fixture(db)
        load_graph(db, _fixture())
        cut = "1999-05-01"
        res = at_cutoff(db, cut, min_us_date="1999-01-01", only_candidates=False)
        f = res["features"]
        assert res["seeds"] == ["fixture-A"], res["seeds"]
        assert res["candidates"] == ["fixture-B", "fixture-C", "fixture-D"], res["candidates"]
        assert "fixture-E" not in f, "E is listed after the cutoff and must not appear"
        assert {i: f[i]["degree"] for i in f} == {"fixture-A": 1, "fixture-B": 2, "fixture-C": 1, "fixture-D": 0}, "degree (E must not add a link)"
        assert [f[i]["seed_nbrs_1"] for i in sorted(f)] == [0, 1, 0, 0], "seed_nbrs_1"
        assert [f[i]["seed_nbrs_2"] for i in sorted(f)] == [0, 0, 1, 0], "seed_nbrs_2 (distance exactly two)"
        assert [f[i]["wcc_size"] for i in sorted(f)] == [3, 3, 3, 1], "wcc_size"
        assert [f[i]["wcc_has_seed"] for i in sorted(f)] == [True, True, True, False], "wcc_has_seed"
        assert abs(f["fixture-C"]["adamic_adar"] - 1 / math.log(2)) < 1e-9 and f["fixture-B"]["adamic_adar"] == 0, "adamic_adar"
        assert [f[i]["addr_shares_seed"] for i in sorted(f)] == [False, False, False, True], "addr_shares_seed"
        assert [f[i]["addr_shares_any"] for i in sorted(f)] == [True, False, False, True], "addr_shares_any"
        assert [f[i]["batch_mate"] for i in sorted(f)] == [False, True, False, False], "batch_mate"
        assert [f[i]["action_size"] for i in sorted(f)] == [2, 2, 1, 1], "action_size"
        days = lambda d: (datetime.date.fromisoformat(cut) - datetime.date.fromisoformat(d)).days
        assert [f[i]["days_since_us"] for i in sorted(f)] == [days("1999-01-01"), days("1999-01-01"), days("1999-02-10"), days("1999-03-01")]
        ref = _reference_ppr({"A": ["B"], "B": ["A", "C"], "C": ["B"], "D": []}, {"A"})
        for k in "ABCD":
            got = f[f"fixture-{k}"]["ppr"]
            assert abs(got - ref[k]) < 1e-6, (f"ppr for {k}: neo4j {got}, reference {ref[k]}. If every value is off by one "
                                              "constant factor, flip PPR_DIVIDE_BY_SOURCES at the top of the module.")
        later = at_cutoff(db, "1999-12-31", min_us_date="1999-01-01", only_candidates=False)["features"]
        assert later["fixture-E"]["degree"] == 1 and later["fixture-C"]["degree"] == 2, "E and its link must appear at the later cutoff"
        extra = at_cutoff(db, cut, extras=True, min_us_date="1999-01-01", only_candidates=False)["extras"]
        assert all("leiden_community" in v and len(v["fastrp"]) == FASTRP_DIM for v in extra.values()), "extras"
        return True
    finally:
        try:
            _remove_fixture(db)
        finally:
            if own:
                db.close()


def _main(argv):
    cmd = argv[0] if argv else "info"
    with Backend() as db:
        if cmd == "info":
            print(json.dumps(db.versions()))
        elif cmd == "schema":
            apply_schema(db)
            print("schema applied")
        elif cmd == "load":
            print(json.dumps(load_graph(db, EDGES, reset="--reset" in argv)))
        elif cmd == "test":
            test(db)
            print("fixture test passed")
        else:
            print("usage: python -I neo4j_backend.py info | schema | load [--reset] | test")
            return 2
    return 0


if __name__ == "__main__":
    try:
        sys.exit(_main(sys.argv[1:]))
    except BackendUnavailable as e:
        print(f"neo4j_backend: {e}")
        sys.exit(1)
