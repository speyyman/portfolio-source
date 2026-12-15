"""Tests for layout.py. Keys like fixture:A are made up for the tests."""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import layout  # noqa: E402

NODES = ["fixture:%s" % c for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"] + ["fixture:addr1", "fixture:lei1"]
EDGES = [("fixture:A", "fixture:B"), ("fixture:A", "fixture:C"), ("fixture:B", "fixture:D"),
         ("fixture:E", "fixture:addr1"), ("fixture:F", "fixture:addr1"), ("fixture:G", "fixture:addr1"),
         ("fixture:H", "fixture:lei1"), ("fixture:I", "fixture:lei1"), ("fixture:A", "fixture:lei1")]


class LayoutTests(unittest.TestCase):
    def test_deterministic_bytes(self):
        a = json.dumps(layout.layout(NODES, EDGES), sort_keys=True)
        b = json.dumps(layout.layout(NODES, EDGES), sort_keys=True)
        self.assertEqual(a, b)

    def test_bounds_and_rounding(self):
        for k, (x, y) in layout.layout(NODES, EDGES).items():
            self.assertTrue(0 <= x <= 1 and 0 <= y <= 1, k)
            self.assertEqual(x, round(x, 3))
            self.assertEqual(y, round(y, 3))

    def test_no_overlap(self):
        c = layout.layout(NODES, EDGES)
        self.assertEqual(len(c), len(NODES))
        self.assertGreaterEqual(layout.min_distance(c), 0.04)

    def test_isolated_and_duplicate_nodes(self):
        c = layout.layout(["fixture:A", "fixture:A", "fixture:B"], [])
        self.assertEqual(len(c), 2)
        self.assertGreaterEqual(layout.min_distance(c), 0.04)

    def test_edges_to_unknown_nodes_ignored(self):
        c = layout.layout(["fixture:A", "fixture:B"], [("fixture:A", "fixture:Z")])
        self.assertEqual(set(c), {"fixture:A", "fixture:B"})

    def test_empty_and_single(self):
        self.assertEqual(layout.layout([], []), {})
        self.assertEqual(layout.layout(["fixture:A"], []), {"fixture:A": (0.5, 0.5)})

    def test_seed_changes_result(self):
        self.assertNotEqual(layout.layout(NODES, EDGES, seed=1), layout.layout(NODES, EDGES, seed=2))


if __name__ == "__main__":
    unittest.main()
