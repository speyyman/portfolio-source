"""Recorded deaths by month (UCDP), the break model, and first counts against final counts."""
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import afghan_kit as k

FIRST, LAST, ASSUMED = "2018-01", "2026-11", "2021-08"
CAND_2026 = ["GEDEvent_v26_01_26_09.csv", "GEDEvent_v26_0_10.csv", "GEDEvent_v26_0_11.csv"]
CAND_2025 = ["GEDEvent_v25_01_25_09.csv", "GEDEvent_v25_0_10.csv", "GEDEvent_v25_0_11.csv", "GEDEvent_v25_0_12.csv"]
MARGIN = 12  # a break needs at least this many months on each side
TYPES = {"1": "State-based", "2": "Non-state", "3": "One-sided"}


def monthly(final, cand):
    keys = k.months(FIRST, LAST)
    rows = {m: {"month": m, "events": 0, "best": 0, "low": 0, "high": 0, "preliminary": m >= "2026-01"} for m in keys}
    for r in [x for x in final if x["year"] <= "2025"] + cand:
        m = r["date_start"][:7]
        if m in rows:
            rows[m]["events"] += 1
            for f in ("best", "low", "high"):
                rows[m][f] += int(r[f])
    return [rows[m] for m in keys]


def design(n, b):
    """Level and trend, then a step in level and a change of trend from month b."""
    return [[1.0, t / 12, float(t >= b), max(t - b, 0) / 12] for t in range(n)]


def fit(y, b):
    x = design(len(y), b)
    beta, mu, dev = k.poisson(x, y)
    return x, beta, mu, dev


def describe(months, y, b):
    x, beta, mu, dev = fit(y, b)
    se = k.hac_errors(x, y, mu)
    ratio = k.math.exp(beta[2])
    return {"break": months[b], "deviance": round(dev), "level_ratio": float(f"{ratio:.3g}"),
            "level_low": float(f"{ratio * k.math.exp(-1.96 * se[2]):.2g}"),
            "level_high": float(f"{ratio * k.math.exp(1.96 * se[2]):.2g}"),
            "trend_before": round(100 * (k.math.exp(beta[1]) - 1), 1),
            "trend_after": round(100 * (k.math.exp(beta[1] + beta[3]) - 1), 1),
            "fitted": [round(v, 1) for v in mu]}


def search(months, y, resamples=300):
    n = len(y)
    devs = {b: fit(y, b)[3] for b in range(MARGIN, n - MARGIN + 1)}
    best = min(devs, key=devs.get)
    mu = fit(y, best)[2]
    ratios = [v / m for v, m in zip(y, mu)]
    rng, chosen = random.Random(20261224), Counter()
    window = range(max(MARGIN, best - 12), min(n - MARGIN, best + 12) + 1)
    for _ in range(resamples):
        shuffled = []
        while len(shuffled) < n:  # blocks of six months keep the link between neighbours
            s = rng.randrange(n - 5)
            shuffled += ratios[s:s + 6]
        fake = [m * r for m, r in zip(mu, shuffled[:n])]
        chosen[min(window, key=lambda b: fit(fake, b)[3])] += 1
    second = min((b for b in devs if abs(b - best) > 1), key=devs.get)
    return {"best": months[best], "profile": [{"month": months[b], "deviance": round(d)} for b, d in devs.items()],
            "resamples": resamples, "resample_months": {months[b]: c for b, c in sorted(chosen.items())},
            "share_in_best": round(100 * chosen[best] / resamples), "next_best_month": months[second],
            "next_best_ratio": round(devs[second] / devs[best], 2)}


def windows(rows, field="best"):
    before = [r[field] for r in rows if r["month"] < ASSUMED]
    after = [r[field] for r in rows if r["month"] > ASSUMED]
    near_b = [r[field] for r in rows if "2019-08" <= r["month"] <= "2021-07"]
    near_a = [r[field] for r in rows if "2021-09" <= r["month"] <= "2023-08"]
    out = {}
    for name, b, a in (("all", before, after), ("two_years", near_b, near_a)):
        out[name] = {"months_before": len(b), "months_after": len(a), "mean_before": round(k.mean(b)), "mean_after": round(k.mean(a)),
                     "fall_percent": round(100 * (1 - k.mean(a) / k.mean(b)), 1)}
    return out


def figure_one(raw):
    final = k.ged_final(raw)
    cand = k.ged_candidates(raw, CAND_2026)
    k.need({r["year"] for r in cand} == {"2026"}, "2026 candidate files hold 2026 only")
    rows = monthly(final, cand)
    for year in range(2018, 2026):
        total = sum(int(r["best"]) for r in final if r["year"] == str(year))
        k.need(sum(r["best"] for r in rows if r["month"].startswith(str(year))) == total, f"monthly sum for {year}")
    k.need(sum(r["best"] for r in rows if r["month"] >= "2026-01") == sum(int(r["best"]) for r in cand if r["date_start"][:7] <= LAST),
           "monthly sum for 2026")
    keys = [r["month"] for r in rows]
    b = keys.index(ASSUMED) + 1  # first full month after August 2021
    variants = {}
    for name, field, drop in (("best", "best", None), ("low", "low", None), ("high", "high", None), ("without_2020", "best", "2020")):
        use = [r for r in rows if not (drop and r["month"].startswith(drop))]
        ks = [r["month"] for r in use]
        y = [r[field] for r in use]
        d = describe(ks, y, ks.index("2021-09"))
        d.pop("fitted")
        s = search(ks, y, 300 if name == "best" else 0) if name == "best" else None
        if s is None:
            devs = {i: fit(y, i)[3] for i in range(MARGIN, len(y) - MARGIN + 1)}
            d["searched_break"] = ks[min(devs, key=devs.get)]
        else:
            d["searched_break"] = s["best"]
        variants[name] = d
        if name == "best":
            searched = s
    slider = []
    for i in range(MARGIN, len(rows) - MARGIN + 1):
        d = describe(keys, [r["best"] for r in rows], i)
        slider.append(d)
    yearly = []
    for year in range(2018, 2027):
        sub = [r for r in rows if r["month"].startswith(str(year))]
        yearly.append({"year": year, "months": len(sub), "preliminary": year == 2026, "events": sum(r["events"] for r in sub),
                       "best": sum(r["best"] for r in sub), "low": sum(r["low"] for r in sub), "high": sum(r["high"] for r in sub)})
    return {"note": "UCDP GED 26.1 to 2025 and candidate events for January to November 2026. Events are placed in the month they start.",
            "monthly": rows, "yearly": yearly, "assumed_break": keys[b], "variants": variants, "search": searched,
            "slider": slider, "windows": windows(rows),
            "unama": {"h1_2021_total": 5183, "h1_2021_per_month": 864, "aug2021_may2023_total": 3774, "aug2021_may2023_per_month": 175,
                      "isil_k_share": 1701,
                      "cross_border_jan_mar_2026": {"killed": 372, "injured": 397, "incidents": 95, "attributed_to_pakistan": 94}, "facts": "F1 F2 F4"}}


# ---- first counts against final counts

def place(r):
    return (r["date_start"][:10], r["adm_2"] or r["adm_1"], frozenset((r["side_a"], r["side_b"])))


def figure_two(raw):
    final = {r["id"]: r for r in k.ged_final(raw) if r["year"] == "2025"}
    cand = {r["id"]: r for r in k.ged_candidates(raw, CAND_2025) if r["year"] == "2025"}
    pairs, left_f, left_c = [], dict(final), {}
    for i, c in cand.items():
        if i in left_f:
            pairs.append((c, left_f.pop(i), "id"))
        else:
            left_c[i] = c
    by_place = defaultdict(list)
    for r in left_f.values():
        by_place[place(r)].append(r)
    for i, c in list(left_c.items()):
        if by_place[place(c)]:
            f = by_place[place(c)].pop()
            del left_f[f["id"]], left_c[i]
            pairs.append((c, f, "date, place and parties"))
    rows = [{"month": f["date_start"][:7], "type": TYPES[f["type_of_violence"]], "first": int(c["best"]), "final": int(f["best"]),
             "status": "kept", "matched_by": how} for c, f, how in pairs]
    rows += [{"month": c["date_start"][:7], "type": TYPES[c["type_of_violence"]], "first": int(c["best"]), "final": None, "status": "dropped"}
             for c in left_c.values()]
    rows += [{"month": f["date_start"][:7], "type": TYPES[f["type_of_violence"]], "first": None, "final": int(f["best"]), "status": "added"}
             for f in left_f.values()]
    rows.sort(key=lambda r: (r["month"], r["type"], r["status"], r["first"] or 0, r["final"] or 0))
    total = {"first_events": len(cand), "first_deaths": sum(int(r["best"]) for r in cand.values()),
             "final_events": len(final), "final_deaths": sum(int(r["best"]) for r in final.values()),
             "kept": len(pairs), "kept_by_id": sum(h == "id" for *_, h in pairs),
             "added_events": len(left_f), "added_deaths": sum(int(r["best"]) for r in left_f.values()),
             "dropped_events": len(left_c), "dropped_deaths": sum(int(r["best"]) for r in left_c.values()),
             "recounted_events": sum(int(c["best"]) != int(f["best"]) for c, f, _ in pairs),
             "recounted_deaths": sum(int(f["best"]) - int(c["best"]) for c, f, _ in pairs)}
    total["change_percent"] = round(100 * (total["final_deaths"] - total["first_deaths"]) / total["first_deaths"], 1)
    k.need(total["final_deaths"] - total["first_deaths"] == total["added_deaths"] - total["dropped_deaths"] + total["recounted_deaths"],
           "the split of the change adds up")
    k.need(sum(r["first"] or 0 for r in rows) == total["first_deaths"] and sum(r["final"] or 0 for r in rows) == total["final_deaths"],
           "the pairs add up to both totals")
    return {"year": 2025, "total": total, "events": rows}


def build(raw):
    return {"conflict": figure_one(raw), "revisions": figure_two(raw)}


def main(raw, out):
    for name, obj in build(raw).items():
        k.write_json(out, name + ".json", obj)


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    main(here / "raw", here / "out")
