import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import helpers  # noqa: E402
import report  # noqa: E402
import review  # noqa: E402

ROOT = helpers.ROOT
EDGES = str(helpers.FIXTURE)
CUT = "2025-07-01"


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.model, cls.final = (str(p) for p in helpers.fixture_files(cls.tmp.name))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def args(self, *extra, frm="us", to="eu", cutoff=CUT, k=10):
        return ["--from", frm, "--to", to, "--cutoff", cutoff, "--k", str(k), "--edges", EDGES,
                "--model", self.model, "--final", self.final, *extra]

    def run_ok(self, *extra, **kw):
        code, text, err = review.run(self.args(*extra, **kw))
        self.assertEqual(code, 0, err)
        return text

    def rows(self, *extra, **kw):
        return json.loads(self.run_ok("--format", "json", *extra, **kw))


class RunTest(Base):
    def test_candidates_labels_and_drivers(self):
        d = self.rows()
        ids = [r["id"] for r in d["rows"]]
        self.assertEqual(sorted(ids), ["9000002", "9000003", "9000004", "9000005"])  # F is after the cutoff, G is before 2022-02-24
        by = {r["id"]: r for r in d["rows"]}
        self.assertTrue(by["9000002"]["later"] and by["9000005"]["later"])
        self.assertFalse(by["9000003"]["later"] or by["9000004"]["later"])  # C is listed after the six months
        self.assertEqual(by["9000002"]["drivers"], [{"id": "9000001", "rel": "link"}])
        self.assertEqual(by["9000005"]["drivers"], [{"id": "9000001", "rel": "address"}])
        self.assertEqual(by["9000004"]["drivers"], [{"id": "9000001", "rel": "link2"}])  # through a GLEIF-only company, never named
        self.assertEqual(by["9000003"]["drivers"], [{"id": "9000001", "rel": "link2"}])
        self.assertTrue(d["labels"]["available"])
        self.assertEqual(d["labels"]["hits"], sum(1 for r in d["rows"] if r["later"]))

    def test_every_format_starts_with_the_backtest_and_has_the_note(self):
        self.assertTrue(self.run_ok().startswith("BACKTEST FOR THIS PAIR"))
        self.assertIn(report.NOTE, self.run_ok())
        j = self.run_ok("--format", "json")
        self.assertEqual(list(json.loads(j))[:2], ["backtest", "note"])
        self.assertEqual(json.loads(j)["note"], report.NOTE)
        c = self.run_ok("--format", "csv")
        self.assertTrue(c.startswith("# BACKTEST FOR THIS PAIR"))
        self.assertIn("# " + report.NOTE, c)
        h = self.run_ok("--format", "html")
        self.assertIn(report.NOTE, h)
        self.assertLess(h.index("BACKTEST FOR THIS PAIR"), h.index("<table"))

    def test_same_bytes_twice(self):
        for fmt in ("table", "json", "csv", "html"):
            self.assertEqual(self.run_ok("--format", fmt), self.run_ok("--format", fmt), fmt)

    def test_same_bytes_from_the_command_line(self):
        cmd = [sys.executable, "-I", str(ROOT / "review.py"), *self.args("--format", "json")]
        a = subprocess.run(cmd, capture_output=True, cwd=self.tmp.name)
        b = subprocess.run(cmd, capture_output=True, cwd=self.tmp.name)
        self.assertEqual(a.returncode, 0, a.stderr)
        self.assertEqual(a.stdout, b.stdout)
        self.assertEqual(a.stdout.decode("utf-8"), self.run_ok("--format", "json"))

    def test_model_pair_where_the_model_won(self):
        d = self.rows()
        self.assertEqual(d["backtest"]["verdict"], "beat")
        self.assertEqual(d["method_used"], "model")
        self.assertIsNone(d["method_line"])
        for r in d["rows"]:
            self.assertAlmostEqual(sum(r["contributions"].values()) + 0.0 - 1.0, r["logit"], places=4)  # intercept is -1.0

    def test_pair_where_the_model_lost_ranks_by_the_best_rule(self):
        d = self.rows(to="uk")
        self.assertEqual(d["backtest"]["verdict"], "did_not_beat")
        self.assertEqual(d["method_used"], "recency")
        self.assertIn("did not beat it in the backtest", d["method_line"])
        by_rule = self.rows("--method", "recency", to="uk")
        self.assertEqual([r["id"] for r in d["rows"]], [r["id"] for r in by_rule["rows"]])
        self.assertTrue(all(r["score"] is None for r in d["rows"]))
        t = self.run_ok(to="uk")
        self.assertIn("did NOT beat", t)
        self.assertIn("ordered by: recency", t)

    def test_uk_pair_uses_only_uk_dates(self):
        d = self.rows(to="uk")
        by = {r["id"]: r for r in d["rows"]}
        self.assertEqual(sorted(by), ["9000001", "9000002", "9000003", "9000004", "9000005"])  # A is a candidate here: the UK never listed it
        # no UK seeds, so no seed drivers
        self.assertTrue(by["9000002"]["later"])  # UK date 2025-10-01
        self.assertFalse(by["9000005"]["later"])
        self.assertTrue(all(r["drivers"] == [] for r in d["rows"]))

    def test_cutoff_before_every_listing_gives_an_empty_list(self):
        t = self.run_ok(cutoff="2021-01-01")
        self.assertIn("No organisation on the US list qualifies", t)
        self.assertTrue(t.startswith("BACKTEST FOR THIS PAIR"))
        self.assertEqual(self.rows(cutoff="2021-01-01")["rows"], [])

    def test_labels_are_not_marked_when_the_window_is_not_in_the_data(self):
        d = self.rows(cutoff="2026-01-01")
        self.assertFalse(d["labels"]["available"])
        self.assertTrue(all(r["later"] is None for r in d["rows"]))

    def test_explain_one_row(self):
        d = self.rows("--explain", "9000002")
        self.assertEqual([r["id"] for r in d["rows"]], ["9000002"])
        self.assertIn("rank", d["rows"][0])
        code, _, err = review.run(self.args("--explain", "1"))
        self.assertEqual(code, 2)
        self.assertIn("not a candidate", err)

    def test_html_is_one_file_without_addresses(self):
        h = self.run_ok("--format", "html")
        self.assertNotIn("http", h)
        self.assertNotIn("src=", h)
        self.assertNotIn("<link", h)
        self.assertIn("prefers-color-scheme: dark", h)
        self.assertIn("<svg", h)

    def test_network_json_for_the_plate(self):
        res = [review.build_result(_Args(self.model, self.final, to=t)) for t in ("eu", "uk")]
        net = report.network_json(res)
        self.assertEqual(net["format"], 1)
        self.assertEqual([v["pair"] for v in net["views"]], ["us-eu", "us-uk"])
        ids = {n["id"] for n in net["views"][0]["nodes"]}
        for e in net["views"][0]["edges"]:
            self.assertTrue(e["a"] in ids and e["b"] in ids)
        self.assertEqual(report.network_json(res), net)


class _Args:
    def __init__(self, model_path, final_path, to="eu"):
        self.frm, self.to, self.cutoff, self.k, self.edges = "us", to, CUT, 25, EDGES
        self.model, self.final, self.method, self.seed, self.explain = model_path, final_path, "model", None, None


class FailLoudlyTest(Base):
    def test_unsupported_directions_run_nothing(self):
        for frm, to in (("eu", "us"), ("eu", "uk"), ("uk", "eu"), ("uk", "us"), ("us", "us")):
            code, text, err = review.run(self.args(frm=frm, to=to))
            self.assertEqual((code, text), (2, ""), (frm, to))
            self.assertTrue(err)
        _, _, err = review.run(self.args(frm="eu", to="uk"))
        self.assertIn("publishes no links", err)

    def test_missing_files_print_no_ranking(self):
        code, text, err = review.run(["--cutoff", CUT, "--edges", EDGES, "--model", "nope/model.json", "--final", "nope/final.json"])
        self.assertEqual((code, text), (3, ""))
        self.assertIn("not found", err)

    def test_a_pair_missing_from_the_backtest_fails(self):
        d = json.loads(Path(self.final).read_text(encoding="utf-8"))
        del d["pairs"]["us-eu"]
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "final.json"
            p.write_text(json.dumps(d), encoding="utf-8")
            code, text, err = review.run(["--cutoff", CUT, "--edges", EDGES, "--model", self.model, "--final", str(p)])
        self.assertEqual((code, text), (3, ""))
        self.assertIn("us-eu", err)

    def test_an_incomplete_backtest_entry_fails(self):
        d = json.loads(Path(self.final).read_text(encoding="utf-8"))
        del d["pairs"]["us-eu"]["precision_at"]
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "final.json"
            p.write_text(json.dumps(d), encoding="utf-8")
            code, text, _ = review.run(["--cutoff", CUT, "--edges", EDGES, "--model", self.model, "--final", str(p)])
        self.assertEqual((code, text), (3, ""))

    def test_protocol_mismatch_fails(self):
        d = json.loads(Path(self.final).read_text(encoding="utf-8"))
        d["protocol_hash"] = "other"
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "final.json"
            p.write_text(json.dumps(d), encoding="utf-8")
            code, text, _ = review.run(["--cutoff", CUT, "--edges", EDGES, "--model", self.model, "--final", str(p)])
        self.assertEqual((code, text), (3, ""))

    def test_bad_cutoff(self):
        code, _, err = review.run(self.args(cutoff="2025-13-40"))
        self.assertEqual(code, 2)


class PlaceholderTest(unittest.TestCase):
    def test_placeholder_output_says_no_backtest_yet(self):
        with tempfile.TemporaryDirectory() as tmp:
            m, f = helpers.placeholder_files(tmp, EDGES, cutoff="2024-01-01")
            code, text, err = review.run(["--from", "us", "--to", "eu", "--cutoff", CUT, "--k", "5", "--edges", EDGES,
                                          "--model", str(m), "--final", str(f)])
            self.assertEqual(code, 0, err)
            self.assertIn("NO BACKTEST YET", text)
            self.assertIn("no backtest yet", text.lower())
            self.assertIn(report.NOTE, text)
            with self.assertRaises(SystemExit):
                helpers.placeholder_files(ROOT / "out", EDGES)


if __name__ == "__main__":
    unittest.main()
