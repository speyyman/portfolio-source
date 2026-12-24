"""Output and output per person (World Bank, UNDP), food prices and the currency (WFP). Figures 5 and 6."""
from collections import defaultdict
from pathlib import Path

import afghan_kit as k

# Typed from the World Bank's Afghanistan Development Update of November 2026 and UNDP (facts.md C3, C4).
GDP_2026_M = 17_246  # millions of 2015 US dollars
UPDATE_PER_PERSON = {2019: 558, 2022: 378, 2026: 342}
GROWTH = {2025: 4.8, 2026: 3.0}
UNDP_GROWTH_2025 = 1.9
BREAKS = {"2021-08": "August 2021, the takeover", "2025-10": "October 2025, the border with Pakistan closes"}
ITEMS = {"Wheat": "Wheat, per kg", "Bread": "Bread, per kg", "Fuel (diesel)": "Diesel, per litre", "Exchange rate": "Afghanis per US dollar"}
NEAR = ["Kandahar", "Zabul", "Paktika", "Paktya", "Khost", "Nangarhar", "Kunar"]
FAR = ["Hirat", "Badghis", "Faryab", "Jawzjan", "Sar-e-pul", "Balkh", "Samangan"]
PRE, POST = 24, 6


def population(raw):
    def rows(name, field, label):
        return {r[label].strip(): k.number(r[field]) for r in k.read_csv(raw / name) if not r[field].startswith("#")}

    y2021 = rows("afg_admpop_adm1_2021_v2.csv", "T_TL", "Admin1_Name")
    y2026 = rows("afg_admpop_adm1_2026.csv", "population_total", "province_name")
    y2027 = rows("afg_estimated_population_2027_dwg_202607_admin1.csv", "Total Estimated Population 2027", "adm1_name")
    printed = y2027.pop("Total")
    k.close(sum(y2027.values()), printed, 40, "2027 provinces add to the file's total")
    k.need(len(y2021) == len(y2026) == len(y2027) == 34, "34 provinces in each population file")
    return {"2021_ocha": round(sum(y2021.values())), "2026_ocha": round(sum(y2026.values())), "2027_ocha_interim": round(printed)}


def economy(raw):
    ind = defaultdict(dict)
    for r in k.read_csv(raw / "indicators_afg.csv"):
        if r["Indicator Code"] in ("NY.GDP.MKTP.KD", "NY.GDP.PCAP.KD", "SP.POP.TOTL", "NY.GDP.MKTP.KD.ZG"):
            ind[r["Indicator Code"]][int(r["Year"])] = float(r["Value"])
    gdp = {y: ind["NY.GDP.MKTP.KD"][y] / 1e6 for y in range(2019, 2025)}
    k.close(gdp[2019], 21_118, 1, "2019 output")
    k.close(gdp[2022], 15_325, 1, "2022 output")
    gdp[2025] = gdp[2024] * (1 + GROWTH[2025] / 100)
    k.close(gdp[2025] * (1 + GROWTH[2026] / 100), GDP_2026_M, 0.002 * GDP_2026_M, "2026 output against the growth rates")
    gdp[2026] = GDP_2026_M
    k.close(100 * (1 - gdp[2026] / gdp[2019]), 18, 0.6, "the Bank's 18 percent below 2019")
    k.close(100 * (gdp[2026] / gdp[2022] - 1), 12.5, 0.1, "the Bank's 12.5 percent above 2022")
    pop = ind["SP.POP.TOTL"]
    people = population(raw)
    index = lambda values, base: {str(y): round(100 * v / base, 1) for y, v in sorted(values.items())}
    old = {y: gdp[y] * 1e6 / pop[y] for y in range(2019, 2026)}
    for y in range(2019, 2025):
        k.close(old[y], ind["NY.GDP.PCAP.KD"][y], 1, f"{y} output per person")
    implied_2026 = GDP_2026_M * 1e6 / UPDATE_PER_PERSON[2026]
    k.close(100 * (1 - UPDATE_PER_PERSON[2026] / UPDATE_PER_PERSON[2019]), 39, 0.5, "the Bank's 39 percent fall per person")
    ocha = {2021: gdp[2021] * 1e6 / people["2021_ocha"], 2026: gdp[2026] * 1e6 / people["2026_ocha"]}
    return {"note": "Millions of 2015 US dollars. 2025 output is 2024 raised by the Bank's 4.8 percent. 2026 is the Bank's forecast.",
            "output_musd": {str(y): round(v) for y, v in sorted(gdp.items())},
            "output_index": index(gdp, gdp[2019]),
            "per_person": {
                "bank_update": {"label": "World Bank, November 2026", "usd": {str(y): v for y, v in UPDATE_PER_PERSON.items()},
                                "index": index(UPDATE_PER_PERSON, UPDATE_PER_PERSON[2019]),
                                "population_2026_implied": round(implied_2026 / 1e6, 1)},
                "bank_indicators": {"label": "World Bank indicators population", "usd": {str(y): round(v) for y, v in old.items()},
                                    "index": index(old, old[2019]), "population_millions": {str(y): round(pop[y] / 1e6, 1) for y in range(2019, 2026)}},
                "ocha": {"label": "OCHA population figures", "usd": {str(y): round(v) for y, v in ocha.items()},
                         "index_2021": {str(y): round(100 * v / ocha[2021], 1) for y, v in ocha.items()},
                         "change_percent": round(100 * (ocha[2026] / ocha[2021] - 1), 1),
                         "output_change_percent": round(100 * (gdp[2026] / gdp[2021] - 1), 1)}},
            "growth_2025": {"world_bank": GROWTH[2025], "undp": UNDP_GROWTH_2025},
            "below_2019_percent": round(100 * (1 - gdp[2026] / gdp[2019]), 1),
            "above_2022_percent": round(100 * (gdp[2026] / gdp[2022] - 1), 1),
            "population": people,
            "money": {"aid_share_of_gdp_2020": 43, "aid_share_of_spending_2020": 75, "gdp_fall_2021": -20.7,
                      "reserves_held_usd": 7.0e9, "to_swiss_fund_usd": 3.5e9, "in_court_usd": 3.5e9, "swiss_fund_end_2025_usd": 4.11e9,
                      "donors_after_aug_2021_usd": 10.72e9, "of_which_us_usd": 3.83e9,
                      "un_cash": [{"period": "December 2021 to January 2024", "usd": 3.8e9, "at_least": True},
                                  {"period": "2024", "usd": 1.28e9}, {"period": "2025", "usd": 0.64e9}],
                      "imports_from_pakistan_share": {"before": 20.1, "after": 0.3}, "facts": "C1 C2 C5 C6 C7 C8 C9 C11"}}


def national(rows, commodity, provinces=None):
    """Median across markets for each month."""
    by = defaultdict(list)
    for r in rows:
        if r["commodity"] == commodity and r["date"] >= "2018" and (provinces is None or r["admin1"] in provinces) and r["price"]:
            by[r["date"][:7]].append(float(r["price"]))
    return {m: k.median(v) for m, v in sorted(by.items())}


def gap(series, month):
    """Average distance, in logs, between the six months from `month` and the trend of the 24 months before."""
    keys = list(series)
    if month not in series:
        return None
    b = keys.index(month)
    if b < PRE or b + POST > len(keys):
        return None
    x = [[1.0, t] for t in range(PRE)]
    a, s = k.ols(x, [k.math.log(series[m]) for m in keys[b - PRE:b]])
    return k.mean(k.math.log(series[keys[b + i]]) - (a + s * (PRE + i)) for i in range(POST))


def shock(series, month):
    """The gap at a real date, and how often other dates give a gap as large."""
    keys = list(series)
    real = gap(series, month)
    used = [keys.index(b) for b in BREAKS if b in keys]
    fakes = []
    for i, m in enumerate(keys):
        if i < PRE or i + POST > len(keys) or any(i - PRE <= u < i + POST for u in used):
            continue
        fakes.append(gap(series, m))
    larger = sum(abs(f) >= abs(real) for f in fakes)
    return {"month": month, "percent": round(100 * (k.math.exp(real) - 1), 1), "other_dates": len(fakes), "other_dates_as_large": larger,
            "share_as_large": round(100 * larger / len(fakes)) if fakes else None}


def prices(raw):
    rows = k.read_csv(raw / "wfp_food_prices_afg.csv")
    rows = [r for r in rows if r["date"] >= "2018"]
    out = {"note": "Median of WFP market prices for each month, in afghanis. A gap is the average of the six months from the date "
                   "against the straight trend of the 24 months before.", "breaks": BREAKS, "items": {}}
    for name, label in ITEMS.items():
        series = national(rows, name)
        item = {"label": label, "months": {m: round(v, 2) for m, v in series.items()},
                "markets": len({r["market"] for r in rows if r["commodity"] == name}),
                "shocks": [shock(series, m) for m in BREAKS]}
        for group, provinces in (("near_pakistan", NEAR), ("far_from_pakistan", FAR)):
            sub = national(rows, name, provinces)
            item[group] = {"months": {m: round(v, 2) for m, v in sub.items()},
                           "gaps": {b: round(100 * (k.math.exp(gap(sub, b)) - 1), 1) for b in BREAKS}}
        out["items"][name] = item
    out["near_provinces"], out["far_provinces"] = NEAR, FAR
    # A second source for the exchange rate: the World Bank's monthly estimates.
    bank = defaultdict(list)
    for r in k.read_csv(raw / "real-time-currency-prices-for-afghanistan.csv"):
        if r["DATES"] >= "2018" and r["c_exchange_rate_unofficial"]:
            bank[r["DATES"][:7]].append(float(r["c_exchange_rate_unofficial"]))
    series = {m: k.median(v) for m, v in sorted(bank.items())}
    out["bank_exchange_rate"] = {"months": {m: round(v, 2) for m, v in series.items()},
                                 "shocks": [shock(series, m) for m in BREAKS]}
    return out


def build(raw):
    return {"economy": economy(raw), "prices": prices(raw)}


def main(raw, out):
    for name, obj in build(raw).items():
        k.write_json(out, name + ".json", obj)


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    main(here / "raw", here / "out")
