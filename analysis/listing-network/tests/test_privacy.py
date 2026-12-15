import json
import re
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import helpers  # noqa: E402
import report  # noqa: E402
import review  # noqa: E402

ROOT = helpers.ROOT
REAL_EDGES = ROOT / "out" / "edges.json"
US_XML = ROOT.parent / "sanctions-lag" / "raw" / "us.xml"
CUTOFFS = ("2024-01-01", "2025-07-01")
ALLOWED_ROW_KEYS = {"rank", "id", "score", "logit", "features", "contributions", "drivers", "later"}
# Built from pieces so that this file does not contain the words it checks for.
BANNED = ["Cla" + "ude", "Anthr" + "opic", "arti" + "ficial intelligence", "L" + "LM", "language " + "model", "assis" + "tant",
          "Copi" + "lot", "G" + "PT", "age" + "nt", "A" + "I"]


def banned_hits(text):
    hits = []
    for w in BANNED:
        if w == "A" + "I":
            found = re.search(r"\b%s\b" % w, text)
        else:
            found = re.search(r"\b%ss?\b" % re.escape(w), text, re.I)
        if found:
            hits.append(w)
    return hits


def org_names(path):
    """Casefolded names of Entity records on the US list (organisations only), 10 characters or longer."""
    names = set()
    for _, el in ET.iterparse(path, events=("end",)):
        tag = el.tag.split("}")[-1]
        if tag != "entity":
            continue
        ns = el.tag[: -len(tag)]
        if (el.findtext(f"{ns}generalInfo/{ns}entityType") or "") == "Entity":
            for n in el.iter(f"{ns}formattedFullName"):
                if n.text and len(n.text.strip()) >= 10:
                    names.add(n.text.strip().casefold())
        el.clear()
    return names


class FixtureOutputTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        m, f = helpers.fixture_files(cls.tmp.name)
        cls.args = ["--edges", str(helpers.FIXTURE), "--model", str(m), "--final", str(f), "--cutoff", "2025-07-01", "--k", "50"]

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def out(self, fmt, to="eu"):
        code, text, err = review.run(self.args + ["--to", to, "--format", fmt])
        self.assertEqual(code, 0, err)
        return text

    def test_rows_hold_only_ids_numbers_and_the_note(self):
        fixture = json.loads(helpers.FIXTURE.read_text(encoding="utf-8"))
        listed = {n["ofac_id"] for n in fixture["nodes"] if n["listed_us"]}
        for to in ("eu", "uk"):
            d = json.loads(self.out("json", to))
            self.assertEqual(d["note"], report.NOTE)
            for r in d["rows"]:
                self.assertEqual(set(r), ALLOWED_ROW_KEYS)
                self.assertIn(r["id"], listed)
                for dr in r["drivers"]:
                    self.assertIn(dr["id"], listed)  # a GLEIF-only company never appears
            text = json.dumps(d)
            self.assertNotIn("lei:", text)
            self.assertNotIn("FIXTUREGLEIFONLY", text)
            self.assertNotIn("Fixtureland", text)  # not even a country text

    def test_no_non_organisation_and_no_unlisted_row(self):
        fixture = json.loads(helpers.FIXTURE.read_text(encoding="utf-8"))
        not_listed = {n["key"] for n in fixture["nodes"] if not n["listed_us"]}
        for fmt in ("table", "json", "csv", "html"):
            text = self.out(fmt)
            for k in not_listed:
                self.assertNotIn(k, text)
        rows = json.loads(self.out("json"))["rows"]
        self.assertNotIn("9000006", [r["id"] for r in rows])
        self.assertNotIn("9000007", [r["id"] for r in rows])  # listed before the study window

    def test_no_name_field_in_any_output(self):
        for fmt in ("table", "json", "csv", "html"):
            text = self.out(fmt).lower()
            self.assertNotIn('"name"', text)
            self.assertNotIn("fixture:", text)  # the readable fixture labels stay in the test file

    def test_html_has_no_address_and_no_banned_word(self):
        h = self.out("html")
        self.assertNotRegex(h, r"https?:")
        self.assertEqual(banned_hits(h), [])

    def test_all_formats_carry_the_note_and_no_banned_word(self):
        for fmt in ("table", "json", "csv", "html"):
            text = self.out(fmt)
            self.assertIn(report.NOTE, text)
            self.assertEqual(banned_hits(text), [], fmt)


class SourceWordsTest(unittest.TestCase):
    def test_no_banned_word_in_the_tool_files(self):
        files = [ROOT / n for n in ("model.py", "review.py", "report.py")] + sorted((ROOT / "tests").glob("*.py")) + [ROOT / "tests" / "fixture.json"]
        for p in files:
            self.assertEqual(banned_hits(p.read_text(encoding="utf-8")), [], p.name)


class RealRunTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not REAL_EDGES.exists():
            raise unittest.SkipTest("out/edges.json is missing, so the real-run privacy scan was skipped")
        cls.tmp = tempfile.TemporaryDirectory()
        cls.model, cls.final = helpers.placeholder_files(cls.tmp.name, str(REAL_EDGES))
        g = json.loads(REAL_EDGES.read_text(encoding="utf-8"))
        cls.listed = {n["ofac_id"] for n in g["nodes"] if n["listed_us"]}
        cls.outputs = []
        for cut in CUTOFFS:
            for to in ("eu", "uk"):
                for fmt in ("table", "json", "csv", "html"):
                    code, text, err = review.run(["--to", to, "--cutoff", cut, "--k", "200", "--format", fmt, "--model", str(cls.model),
                                                  "--final", str(cls.final)])
                    assert code == 0, err
                    cls.outputs.append((cut, to, fmt, text))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_ids_are_listed_organisations_and_no_gleif_company(self):
        for cut, to, fmt, text in self.outputs:
            if fmt != "json":
                continue
            d = json.loads(text)
            self.assertTrue(d["rows"])
            for r in d["rows"]:
                self.assertEqual(set(r), ALLOWED_ROW_KEYS)
                self.assertIn(r["id"], self.listed)
                for dr in r["drivers"]:
                    self.assertIn(dr["id"], self.listed)
            self.assertNotIn("lei:", text)

    def test_every_output_starts_with_the_backtest_block_and_has_the_note(self):
        for cut, to, fmt, text in self.outputs:
            self.assertIn(report.NOTE, text)
            if fmt == "html":
                self.assertLess(text.index("BACKTEST FOR THIS PAIR"), text.index("<table"), (cut, to))
            elif fmt == "json":
                self.assertTrue(text.startswith('{\n "backtest"'), (cut, to))
            elif fmt == "csv":
                self.assertTrue(text.startswith("# BACKTEST FOR THIS PAIR"), (cut, to))
            else:
                self.assertTrue(text.startswith("BACKTEST FOR THIS PAIR"), (cut, to))
            self.assertIn("no backtest yet" if fmt == "json" else "NO BACKTEST YET", text)

    def test_html_files_have_no_address(self):
        for cut, to, fmt, text in self.outputs:
            if fmt == "html":
                self.assertNotRegex(text, r"https?:")

    def test_no_organisation_name_appears_in_any_output(self):
        if not US_XML.exists():
            self.skipTest("../sanctions-lag/raw/us.xml is not present, so the name scan was skipped")
        names = org_names(US_XML)
        self.assertGreater(len(names), 1000)
        for cut, to, fmt, text in self.outputs:
            low = text.casefold()
            found = sorted(n for n in names if n in low)
            self.assertEqual(found, [], (cut, to, fmt))  # a leaked name would be printed here


if __name__ == "__main__":
    unittest.main()
