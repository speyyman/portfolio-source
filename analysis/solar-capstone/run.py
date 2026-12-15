"""Finish the capstone analysis on the plant's raw 10-minute readings.

The readings are private and are not in this repository. Only the scores in
out/results.json are kept. Run: python run.py <folder with 2019..2022 subfolders>
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split

CAP10 = 51_000 / 6          # most energy the 51 MW plant can deliver in 10 minutes, kWh
TEST_YEAR = 2022
W = {"Irradiance(siemensdb)": "irr", "AmbientTemp(siemensdb)": "ta", "ModuleTemp(siemensdb)": "tm",
     "PPCSetpoint(siemensdb)": "setpoint", "availability": "avail"}


def load(root):
    frames = []
    for year in range(2019, 2023):
        e = pd.read_csv(root / str(year) / "Energy.csv", na_values=["null"])
        e.columns = [c.strip().lower() for c in e.columns]
        w = pd.read_csv(root / str(year) / "Weather.csv", na_values=["null"])
        w = w[["UTC_timestamp", *W]].rename(columns=W)
        e = e[["utc_timestamp", "total generation"]].rename(columns={"utc_timestamp": "UTC_timestamp", "total generation": "gen"})
        frames.append(e.merge(w, on="UTC_timestamp"))
    d = pd.concat(frames)
    d["t"] = pd.to_datetime(d.pop("UTC_timestamp"), format="%m/%d/%Y %H:%M")
    d = d.apply(lambda s: s if s.name == "t" else pd.to_numeric(s, errors="coerce"))
    return d.drop_duplicates("t").set_index("t").sort_index()


def clean(d):
    limits = {"gen": (0, CAP10 * 1.01), "irr": (0, 1400), "tm": (-10, 80), "avail": (0, 100), "setpoint": (0, 51)}
    removed = {}
    for col, (lo, hi) in limits.items():
        bad = d[col].notna() & ~d[col].between(lo, hi)
        removed[col] = int(bad.sum())
        d.loc[bad, col] = np.nan
    removed["ambient_temperature_impossible"] = int((d.ta.notna() & ~d.ta.between(-10, 55)).sum())
    removed["ambient_temperature_impossible_2019"] = int((d.ta.notna() & ~d.ta.between(-10, 55) & (d.index.year == 2019)).sum())
    return d, removed


def score(y, p, cap, base=None):
    err = np.asarray(p) - np.asarray(y)
    out = {"mae_pct": 100 * np.mean(np.abs(err)) / cap,
           "rmse_pct": 100 * np.sqrt(np.mean(err ** 2)) / cap,
           "r2": 1 - np.sum(err ** 2) / np.sum((y - np.mean(y)) ** 2)}
    if base is not None:
        out["skill_pct"] = 100 * (1 - out["rmse_pct"] / base)
    return {k: round(float(v), 3) for k, v in out.items()}


def physical(train, test):
    """Output in proportion to sunlight, less 0.4% per degree of panel temperature above 25 C."""
    x = lambda f: (f.irr / 1000 * (1 - 0.004 * (f.tm - 25))).to_numpy()
    k = np.dot(x(train), train.gen) / np.dot(x(train), x(train))
    return np.clip(k * x(test), 0, CAP10)


def same_time(d):
    cols = ["irr", "tm", "avail", "setpoint"]
    f = d[cols + ["gen"]].dropna()
    f = f[f.irr > 20]
    train, test = f[f.index.year < TEST_YEAR], f[f.index.year == TEST_YEAR]
    base = score(test.gen, physical(train, test), CAP10)
    lin = LinearRegression().fit(train[cols], train.gen)
    gbm = HistGradientBoostingRegressor(random_state=0).fit(train[cols], train.gen)
    res = {"physical": base,
           "linear": score(test.gen, np.clip(lin.predict(test[cols]), 0, CAP10), CAP10, base["rmse_pct"]),
           "boosted_trees": score(test.gen, np.clip(gbm.predict(test[cols]), 0, CAP10), CAP10, base["rmse_pct"])}
    # the capstone's way of testing, for comparison: rows picked at random
    a, b = train_test_split(f, test_size=0.2, random_state=0)
    gbm = HistGradientBoostingRegressor(random_state=0).fit(a[cols], a.gen)
    res["boosted_trees_random_split"] = score(b.gen, np.clip(gbm.predict(b[cols]), 0, CAP10), CAP10)
    res["rows"] = {"train": len(train), "test": len(test)}
    return res


def hourly(d):
    h = d[["gen", "irr", "tm"]].resample("1h").agg(["sum", "mean", "count"])
    full = (h[("gen", "count")] == 6) & (h[("irr", "count")] == 6) & (h[("tm", "count")] == 6)
    out = pd.DataFrame({"gen": h[("gen", "sum")], "irr": h[("irr", "mean")], "tm": h[("tm", "mean")]})
    return out.where(full)


def features(h, lead):
    """Inputs known `lead` hours before the hour being forecast (1 or 24)."""
    x = pd.DataFrame(index=h.index)
    days = pd.concat([h.gen.shift(24 * k) for k in range(1, 16)], axis=1)
    x["hour"], x["doy"] = h.index.hour, h.index.dayofyear
    x["yesterday"] = h.gen.shift(24)
    x["week_mean"] = days.iloc[:, :7].mean(axis=1)
    x["best_15d"] = days.max(axis=1)
    if lead == 1:
        for k in (1, 2, 3):
            x[f"gen_{k}"], x[f"irr_{k}"] = h.gen.shift(k), h.irr.shift(k)
        x["tm_1"] = h.tm.shift(1)
        x["best_1"] = x.best_15d.shift(1)
    return x


def forecast(h, lead):
    x, cap = features(h, lead), 51_000
    ok = h.gen.notna() & (h.irr > 20) & x.yesterday.notna()
    if lead == 1:
        ok &= x.gen_1.notna()
    train, test = ok & (h.index.year < TEST_YEAR), ok & (h.index.year == TEST_YEAR)
    model = HistGradientBoostingRegressor(random_state=0, max_iter=300, learning_rate=0.05)
    model.fit(x[train], h.gen[train])
    y = h.gen[test]
    if lead == 1:
        # last hour, rescaled by how much the clearest recent days change between the two hours
        ratio = (x.best_15d / x.best_1.where(x.best_1 > 500)).fillna(1).clip(0.2, 5)
        baselines = {"last_hour": x.gen_1[test], "last_hour_adjusted": np.clip(x.gen_1 * ratio, 0, cap)[test]}
    else:
        baselines = {"same_hour_yesterday": x.yesterday[test], "same_hour_week_mean": x.week_mean[test]}
    res = {k: score(y, v, cap) for k, v in baselines.items()}
    best = min(r["rmse_pct"] for r in res.values())
    res["model"] = score(y, np.clip(model.predict(x[test]), 0, cap), cap, best)
    res["rows"] = {"train": int(train.sum()), "test": int(test.sum())}
    return res


def main():
    d, removed = clean(load(Path(sys.argv[1])))
    h = hourly(d)
    results = {"test_year": TEST_YEAR, "test_until": str(d.index.max().date()),
               "readings": len(d), "removed_as_impossible": removed,
               "same_time": same_time(d), "next_hour": forecast(h, 1), "next_day": forecast(h, 24)}
    out = Path(__file__).resolve().parent / "out" / "results.json"
    out.write_text(json.dumps(results, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(out.read_text())


if __name__ == "__main__":
    main()
