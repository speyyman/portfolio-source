import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import helpers  # noqa: F401,E402  (puts the tool folder on the path)
import model  # noqa: E402


def table():
    """Hand-made candidate table. Ids are made up."""
    def f(days, batch, nb1, nb2=0):
        return {"days_since_us": days, "n_programmes": 1, "batch_mate": batch, "has_lei": 0, "action_size": 5,
                "degree": nb1, "seed_nbrs_1": nb1, "seed_nbrs_2": nb2, "ppr": 0.0, "adamic_adar": 0.0, "addr_shares_seed": 0,
                "addr_shares_any": 0, "gleif_seed": 0, "wcc_has_seed": int(nb1 > 0), "wcc_size": 1}
    feats = {"10": f(300, 0, 0), "11": f(100, 0, 0), "12": f(500, 1, 0), "13": f(700, 0, 2), "14": f(50, 1, 1)}
    return {"candidates": ["10", "11", "12", "13", "14"], "seeds": ["1"], "features": feats}


class RegressionTest(unittest.TestCase):
    def test_fits_group_frequencies(self):
        # one feature, two groups: x=0 has 2 of 4 positive, x=1 has 3 of 4. Without a penalty the fitted
        # probabilities are the group frequencies 0.5 and 0.75.
        ids = [str(i) for i in range(8)]
        feats = {i: {"x": 0.0 if n < 4 else 1.0} for n, i in enumerate(ids)}
        y = dict(zip(ids, [0, 1, 0, 1, 1, 1, 1, 0]))
        block = model.fit(feats, ids, y, ["x"], penalty=0.0, iterations=6000)
        self.assertAlmostEqual(model.score_one(block, {"x": 0.0})[0], 0.5, places=3)
        self.assertAlmostEqual(model.score_one(block, {"x": 1.0})[0], 0.75, places=3)

    def test_penalty_shrinks_coefficients(self):
        ids = [str(i) for i in range(8)]
        feats = {i: {"x": float(n % 2)} for n, i in enumerate(ids)}
        y = dict(zip(ids, [0, 0, 0, 1, 1, 1, 0, 1]))
        free = model.fit(feats, ids, y, ["x"], penalty=0.0, iterations=3000)
        tight = model.fit(feats, ids, y, ["x"], penalty=2.0, iterations=3000)
        self.assertLess(abs(tight["coef"][0]), abs(free["coef"][0]))

    def test_same_input_same_block(self):
        t = table()
        y = {i: int(i in ("12", "14")) for i in t["candidates"]}
        a = model.fit(t["features"], t["candidates"], y, ["days_since_us", "batch_mate", "seed_nbrs_1"], seed=3)
        b = model.fit(t["features"], t["candidates"], y, ["days_since_us", "batch_mate", "seed_nbrs_1"], seed=3)
        self.assertEqual(a, b)

    def test_contributions_add_up_to_the_logit(self):
        t = table()
        y = {i: int(i in ("12", "14")) for i in t["candidates"]}
        names = ["days_since_us", "batch_mate", "seed_nbrs_1", "degree"]
        block = model.fit(t["features"], t["candidates"], y, names)
        for i in t["candidates"]:
            p, logit, c = model.score_one(block, t["features"][i])
            self.assertAlmostEqual(block["intercept"] + sum(c.values()), logit, places=12)
            self.assertAlmostEqual(p, 1 / (1 + math.exp(-logit)), places=12)


class RuleTest(unittest.TestCase):
    def test_baselines_order_a_hand_made_table(self):
        t = table()
        self.assertEqual(model.order("recency", t, {}), ["14", "11", "10", "12", "13"])
        self.assertEqual(model.order("batch", t, {}), ["14", "12", "11", "10", "13"])
        self.assertEqual(model.order("link", t, {}), ["14", "13", "11", "10", "12"])

    def test_random_is_fixed_by_the_seed(self):
        t = table()
        self.assertEqual(model.order("random", t, {}, seed=5), model.order("random", t, {}, seed=5))
        self.assertEqual(sorted(model.order("random", t, {}, seed=6)), sorted(t["candidates"]))

    def test_model_without_a_block_fails_loudly(self):
        with self.assertRaises(model.ModelError):
            model.order("model", table(), {})

    def test_rank_returns_contributions_and_drivers(self):
        t = table()
        y = {i: int(i in ("12", "14")) for i in t["candidates"]}
        names = ["days_since_us", "batch_mate", "seed_nbrs_1"]
        spec = {"model": model.fit(t["features"], t["candidates"], y, names), "verdict": "beat", "best_rule": "batch"}
        out = model.rank(t, spec, "model", k=3, drivers_fn=lambda i: [{"id": "1", "rel": "link"}])
        self.assertEqual(out["method_used"], "model")
        self.assertEqual([r["rank"] for r in out["rows"]], [1, 2, 3])
        for r in out["rows"]:
            self.assertEqual(set(r["contributions"]), set(names))
            self.assertAlmostEqual(spec["model"]["intercept"] + sum(r["contributions"].values()), r["logit"], places=4)
            self.assertEqual(r["drivers"], [{"id": "1", "rel": "link"}])

    def test_a_lost_model_is_replaced_by_the_best_rule(self):
        t = table()
        spec = {"model": None, "verdict": "did_not_beat", "best_rule": "recency"}
        out = model.rank(t, spec, "model", k=5)
        self.assertEqual(out["method_used"], "recency")
        self.assertIn("did not beat", out["method_line"])
        self.assertEqual([r["id"] for r in out["rows"]], model.order("recency", t, {}))
        self.assertIsNone(out["rows"][0]["score"])


class DateTest(unittest.TestCase):
    def test_add_months(self):
        self.assertEqual(model.add_months("2025-07-01", 6), "2026-01-01")
        self.assertEqual(model.add_months("2025-08-31", 6), "2026-02-28")
        self.assertEqual(model.add_months("2025-12-15", 1), "2026-01-15")

    def test_later_flags(self):
        f = model.later_flags(["1", "2", "3", "4"], {"1": "2025-07-01", "2": "2025-12-31", "3": "2026-01-01", "4": "2025-06-30"}, "2025-07-01")
        self.assertEqual(f, {"1": True, "2": True, "3": False, "4": False})


if __name__ == "__main__":
    unittest.main()
