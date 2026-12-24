"""Aid asked for and recorded (OCHA FTS), people in need, and hunger (IPC). Figures 3 and 4."""
from pathlib import Path

import afghan_kit as k

PLANS = {2018: [645], 2019: [672], 2020: [929], 2021: [1031, 1057], 2022: [1100], 2023: [1117], 2024: [1185], 2025: [1263],
         2026: [1502], 2027: [1703]}
# People in need by plan year, from the plan pages (facts.md D6). 2027 is the plan published on 14 December 2026.
IN_NEED = {2022: 24_400_000, 2023: 29_200_000, 2024: 23_700_000, 2025: 22_900_000, 2026: 21_900_000, 2027: 16_300_000}
# The same 2026 plan on humanitarianaction.info, accessed 24 December 2026 (facts.md D4).
OTHER_2026 = 586_200_000
# IPC's winter 2020 to 2021 projection is older than the file. It comes from the food security cluster slides (facts.md D3).
WINTER_2020 = 16_900_000


def plan(raw, pid, group):
    return k.read_json(raw / f"fts_plan_{pid}_{group}.json")["data"]


def totals(raw):
    listed = {r["id"]: r for r in k.read_csv(raw / "fts_requirements_funding_afg.csv") if r["id"]}
    rows = []
    for year, pids in PLANS.items():
        items = []
        for pid in pids:
            data = plan(raw, pid, "organization")
            report = data["report1"]["fundingTotals"]
            funded = report["total"]
            donors = report["objects"][0]["singleFundingObjects"] if report["objects"] else []
            single = sum(d.get("totalFunding", 0) for d in donors)
            need = data["requirements"]["totalRevisedReqs"]
            k.need(single <= funded + 1, f"plan {pid}: donors do not exceed the total")
            if str(pid) in listed:
                k.close(funded, k.number(listed[str(pid)]["funding"]), max(0.01 * funded, 1), f"plan {pid}: API and HDX funding")
                k.close(need, k.number(listed[str(pid)]["requirements"]), 1, f"plan {pid}: API and HDX requirement")
            us = sum(d["totalFunding"] for d in donors if d["name"] == "United States of America, Government of")
            items.append({"plan_id": pid, "asked": need, "recorded": funded, "us": us})
        row = {"year": year, "asked": sum(i["asked"] for i in items), "recorded": sum(i["recorded"] for i in items),
               "us": sum(i["us"] for i in items), "plans": items, "in_need": IN_NEED.get(year)}
        row["us_share"] = round(100 * row["us"] / row["recorded"], 1) if row["recorded"] else None
        row["funded_percent"] = round(100 * row["recorded"] / row["asked"], 1) if row["asked"] else None
        row["per_person"] = round(row["recorded"] / row["in_need"], 1) if row["in_need"] and row["recorded"] else None
        rows.append(row)
    return rows


def by_money_year(raw):
    """The 2026 plan split by the usage year the source gave the money in."""
    report = plan(raw, 1502, "year")["report1"]["fundingTotals"]
    parts = {o["name"]: o["totalFunding"] for o in report["objects"][0]["singleFundingObjects"]}
    k.need(sum(parts.values()) <= report["total"] + 1, "2026 money years do not exceed the total")
    out = [{"money_year": y, "usd": v} for y, v in sorted(parts.items())]
    rest = report["total"] - sum(parts.values())
    if rest:
        out.append({"money_year": "shared or not stated", "usd": rest})
    return out


def winters(raw):
    national = k.read_csv(raw / "ipc_afg_national_long.csv")
    out = [{"winter": "2020 to 2021", "from": "2020-11", "people": WINTER_2020, "share": None, "population": None,
            "phase4": None, "source": "Food security cluster slides"}]
    for year in range(2021, 2027):
        pick = {r["Phase"]: r for r in national if r["From"] == f"{year}-11-01" and r["Validity period"].endswith("projection")}
        k.need({"3+", "4", "all"} <= set(pick), f"winter {year} in the IPC file")
        pop = int(pick["all"]["Number"])
        people = int(pick["3+"]["Number"])
        k.close(sum(int(pick[p]["Number"]) for p in ("1", "2", "3", "4", "5")), pop, 10, f"winter {year}: phases add to the population")
        k.close(sum(int(pick[p]["Number"]) for p in ("3", "4", "5")), people, 3, f"winter {year}: phase 3+")
        out.append({"winter": f"{year} to {year + 1}", "from": f"{year}-11", "to": pick["3+"]["To"][:7], "people": people, "population": pop,
                    "share": round(100 * people / pop, 1), "phase4": int(pick["4"]["Number"]), "analysis": pick["3+"]["Date of analysis"],
                    "source": "IPC"})
    return out


def split(pop1, num1, pop2, num2):
    """Change in a count split into a rate part and a population part, averaged over both orders."""
    r1, r2 = num1 / pop1, num2 / pop2
    rate = (r2 - r1) * (pop1 + pop2) / 2
    population = (pop2 - pop1) * (r1 + r2) / 2
    k.close(rate + population, num2 - num1, 1, "the two parts add to the change")
    return {"people_before": num1, "people_after": num2, "change": round(num2 - num1), "population_before": pop1,
            "population_after": pop2, "share_before": round(100 * r1, 1), "share_after": round(100 * r2, 1),
            "share_change": round(100 * (r2 - r1), 1), "rate_part": round(rate), "population_part": round(population),
            "rate_first_order": [round((r2 - r1) * pop1), round((pop2 - pop1) * r2)],
            "population_first_order": [round((r2 - r1) * pop2), round((pop2 - pop1) * r1)]}


def province(area):
    name = area.replace(" Rural", "").replace(" Urban", "")
    return {"Wardak": "Maidan Wardak", "Sari pul": "Sar-e-Pul", "Helmand": "Hilmand"}.get(name, name)


def areas(raw):
    """The same split with areas matched by province, because IPC divided several areas between 2021 and 2026."""
    rows = k.read_csv(raw / "ipc_afg_area_long.csv")
    got = {}
    for year, analysis in ((2021, "Oct 2021"), (2026, "Sep 2026")):
        data, names = {}, set()
        for r in rows:
            if r["Date of analysis"] == analysis and r["Validity period"] == "first projection" and r["Phase"] in ("3+", "all"):
                p = province(r["Area"])
                names.add(r["Area"])
                data.setdefault(p, {"3+": 0, "all": 0})[r["Phase"]] += int(r["Number"])
        got[year] = (data, names)
    common = sorted(set(got[2021][0]) & set(got[2026][0]))
    sums = {y: {p: sum(got[y][0][n][p] for n in common) for p in ("3+", "all")} for y in got}
    lower = sum(got[2026][0][p]["3+"] / got[2026][0][p]["all"] < got[2021][0][p]["3+"] / got[2021][0][p]["all"] for p in common)
    out = split(sums[2021]["all"], sums[2021]["3+"], sums[2026]["all"], sums[2026]["3+"])
    out.update({"areas_before": len(got[2021][1]), "areas_after": len(got[2026][1]), "provinces": len(common),
                "provinces_share_fell": lower,
                "by_province": [{"province": p, "share_before": round(100 * got[2021][0][p]["3+"] / got[2021][0][p]["all"], 1),
                                 "share_after": round(100 * got[2026][0][p]["3+"] / got[2026][0][p]["all"], 1)} for p in common]})
    return out


def build(raw):
    rows = totals(raw)
    w = winters(raw)
    money_years = by_money_year(raw)
    a, b = w[1], w[-1]
    hunger = {"note": "IPC winter projections, people in crisis or worse (phase 3 and above). Projections are not outcomes.",
              "winters": w, "bridge": split(a["population"], a["people"], b["population"], b["people"]), "areas": areas(raw)}
    recorded_2026 = next(r for r in rows if r["year"] == 2026)["recorded"]
    aid = {"note": "US dollars in current prices, read from the OCHA FTS interface on 24 December 2026. 2027 is the plan published on 14 December 2026.",
           "years": rows, "plan_2026_by_money_year": money_years,
           "range_2026": {"fts_usd": recorded_2026, "other_usd": OTHER_2026,
                          "per_person_low": round(OTHER_2026 / IN_NEED[2026], 1), "per_person_high": round(recorded_2026 / IN_NEED[2026], 1)}}
    return {"aid": aid, "hunger": hunger}


def main(raw, out):
    for name, obj in build(raw).items():
        k.write_json(out, name + ".json", obj)


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    main(here / "raw", here / "out")
