"""Returns from Iran and Pakistan (UNHCR, IOM). Figure 7."""
import csv
from pathlib import Path

import afghan_kit as k

# Totals typed from UNHCR and IOM reports (facts.md E2 to E5).
Y2026 = {"Iran": {"total": 730_400, "deported": 624_300}, "Pakistan": {"total": 736_200, "deported": 75_600}}
IRAN_2025 = {"total": 1_900_000, "deported": 1_260_000}
PAKISTAN_2026 = {"pakistan_side_to_5_december": 846_041, "unhcr": 738_100}
IOM_2025_TO_NOV_2026 = 4_290_152
SINCE_SEP_2023 = 6_750_000
POLICY = [{"month": "2025-03", "label": "20 March 2025: temporary papers expire in Iran"},
          {"month": "2025-04", "label": "1 April 2025: second phase of Pakistan's plan"},
          {"month": "2025-06", "label": "June 2025: war between Iran and Israel"},
          {"month": "2025-07", "label": "4 July 2025: about 40,000 cross in one day"}]
FILES = {2025: "afghan-refugee-returnee-2025.csv", 2026: "afghan-refugee-returnee-2026.csv"}
MONTH = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def assisted(raw, year):
    """UNHCR's table: a row for each month, then one row for each country of asylum under it."""
    with open(raw / FILES[year], encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.reader(f) if r and r[0].strip()]
    head = next(r for r in rows if r[0].strip() == "Row Labels")
    provinces = [h.strip() for h in head[1:-1]]
    months, month, grand = {}, None, None
    for r in rows[rows.index(head) + 1:]:
        label = r[0].strip()
        values = [k.number(v) for v in r[1:len(head)]]
        if label in MONTH:
            month = f"{year}-{MONTH.index(label) + 1:02d}"
            months[month] = {"printed": values, "countries": {}}
        elif label == "Grand Total":
            grand = values
        elif month:
            months[month]["countries"][label] = values
    mismatched = []
    for m, v in months.items():
        summed = [sum(column) for column in zip(*v["countries"].values())]
        if summed[-1] != v["printed"][-1]:  # the country rows are the ones that add to the grand total
            mismatched.append({"month": m, "month_row": round(v["printed"][-1]), "country_rows": round(summed[-1])})
        k.close(sum(summed[:-1]), summed[-1], 0, f"{m}: provinces add to the month")
        v.update(total=summed[-1], by_country={c: x[-1] for c, x in v["countries"].items()}, by_province=dict(zip(provinces, summed[:-1])))
    total = sum(v["total"] for v in months.values())
    k.close(total, grand[-1], 0, f"{year}: months add to the file's grand total")
    by_province = {p: round(sum(v["by_province"][p] for v in months.values())) for p in provinces}
    for i, p in enumerate(provinces):
        k.close(by_province[p], grand[i], 0, f"{year}: {p}")
    return months, by_province, round(total), mismatched


def build(raw):
    monthly, provinces, totals, mismatched = [], {}, {}, []
    for year in FILES:
        months, by_province, total, wrong = assisted(raw, year)
        mismatched += wrong
        totals[str(year)] = total
        provinces[str(year)] = by_province
        for m, v in sorted(months.items()):
            monthly.append({"month": m, "total": round(v["total"]),
                            "Pakistan": round(v["by_country"].get("Pakistan", 0)), "Iran": round(v["by_country"].get("Iran", 0)),
                            "other": round(v["total"] - v["by_country"].get("Pakistan", 0) - v["by_country"].get("Iran", 0))})
    border = []
    for name, v in Y2026.items():
        border.append({"country": name, "total": v["total"], "deported": v["deported"], "not_deported": v["total"] - v["deported"],
                       "deported_percent": round(100 * v["deported"] / v["total"])})
    feed = k.read_json(raw / "unhcr_returns_monthly.json")["data"][0]
    all_2026 = int(feed["individuals"])
    other = all_2026 - sum(v["total"] for v in Y2026.values())
    k.need(0 <= other < 0.005 * all_2026, "the two borders add to UNHCR's own total, less other countries")
    history = {}
    for r in k.read_csv(raw / "solutions_originating_afg.csv"):
        if r["Year"].isdigit():
            history[int(r["Year"])] = history.get(int(r["Year"]), 0) + k.number(r["Refugee returns"])
    gap = PAKISTAN_2026["pakistan_side_to_5_december"] - PAKISTAN_2026["unhcr"]
    by = {r["month"]: r for r in monthly}
    before = [by[f"2025-{m:02d}"]["Pakistan"] for m in (1, 2, 3)]
    after = [by[f"2025-{m:02d}"]["Pakistan"] for m in (4, 5, 6)]
    return {"returns": {
        "note": "Border totals count crossings, so one person can be counted twice. The monthly series counts only registered refugees "
                "returning with UNHCR help, a small part of all returns.",
        "border_2026": {"from": "2026-01-01", "to": "2026-11-28", "countries": border, "unhcr_total_all_countries": all_2026, "other": other},
        "iran_2025": dict(IRAN_2025, deported_percent=round(100 * IRAN_2025["deported"] / IRAN_2025["total"])),
        "pakistan_2026_two_counts": dict(PAKISTAN_2026, gap=gap, gap_percent=round(100 * gap / PAKISTAN_2026["unhcr"])),
        "iom_2025_to_7_november_2026": IOM_2025_TO_NOV_2026, "since_15_september_2023": SINCE_SEP_2023,
        "assisted_monthly": monthly, "assisted_total": totals, "assisted_by_province": provinces, "assisted_table_mismatches": mismatched, "policy_dates": POLICY,
        "assisted_pakistan_around_april_2025": {"mean_jan_to_mar": round(k.mean(before)), "mean_apr_to_jun": round(k.mean(after))},
        "registered_refugee_returns_by_year": [{"year": y, "people": round(v)} for y, v in sorted(history.items()) if y >= 2002],
    }}


def main(raw, out):
    for name, obj in build(raw).items():
        k.write_json(out, name + ".json", obj)


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    main(here / "raw", here / "out")
