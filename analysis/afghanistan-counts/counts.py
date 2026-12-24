"""Women's work and school (figure 10) and the table of disputed counts (figure 9)."""
from pathlib import Path

import afghan_kit as k

# Typed from UNESCO, UNICEF, the ILO and UN Women (facts.md B8, B9). The rise is taken between the two UNESCO counts only.
SCHOOL = [{"year": 2025, "by": "UNESCO", "girls_barred_millions": 2.2, "source": "UNESCO, August 2025"},
          {"year": 2026, "by": "UNESCO", "girls_barred_millions": 2.4, "source": "UNESCO, August 2026"},
          {"year": 2026, "by": "UNICEF", "girls_barred_millions": 2.6, "more_than": True, "source": "UNICEF, August 2026, since 2021"}]
SURVEY = {"women_employed_percent": 7, "men_employed_percent": 84, "source": "UN Women surveys"}
ILO_BRIEF = {"2019": 18.3, "2020": 16.5, "2026": 5.1}



def gender(raw):
    rows = k.read_csv(raw / "indicators_afg.csv")
    series = {}
    for key, code in (("women", "SL.TLF.CACT.FE.ZS"), ("men", "SL.TLF.CACT.MA.ZS")):
        series[key] = {r["Year"]: round(float(r["Value"]), 1) for r in rows if r["Indicator Code"] == code and r["Year"] >= "2015"}
    k.close(series["women"]["2019"], ILO_BRIEF["2019"], 0.1, "2019 share matches the ILO brief")
    k.close(series["women"]["2020"], ILO_BRIEF["2020"], 0.1, "2020 share matches the ILO brief")
    girls = sum(k.number(r["secondary_age girls (13\u201317)"]) for r in k.read_csv(raw / "afg_admpop_adm1_2026.csv")
                if not r["admin0_name"].startswith("#"))
    cohort = girls / 5
    rise = (SCHOOL[1]["girls_barred_millions"] - SCHOOL[0]["girls_barred_millions"]) * 1e6
    return {"note": "Labour force shares are ILO modelled estimates for ages 15 and over, as carried in the World Bank indicators.",
            "labour_force": series, "ilo_brief": ILO_BRIEF, "survey": SURVEY, "school": SCHOOL,
            "cohort_check": {"girls_aged_13_to_17_2026": round(girls, -3), "one_year_of_age": round(cohort, -3), "rise_in_count": round(rise),
                             "rise_as_share_of_one_year": round(100 * rise / cohort)}}


def row(topic, what, low, high, low_by, high_by, unit, note=""):
    k.need(0 < low <= high, topic + " " + what)
    return {"topic": topic, "what": what, "low": low, "high": high, "low_by": low_by, "high_by": high_by, "unit": unit,
            "ratio": round(high / low, 2), "note": note}


def disputed(d):
    year = {r["year"]: r for r in d["conflict"]["yearly"]}
    rows = [
        row("Violence", "Dead at Abbey Gate, 26 August 2021, Afghans", 160, 170, "US Justice Department, April 2026",
            "US military review as reported by AP, February 2022", "people"),
        row("Violence", "Dead in the Kabul hospital strike, 16 March 2026", 269, 411, "UNAMA, at least, May 2026",
            "Taliban authorities, more than", "people", "Pakistan denies that any hospital or civilian facility was targeted."),
        row("Violence", "Civilians killed in Paktika, 23 December 2026", 8, 12, "UNAMA, at least", "Kabul", "people",
            "Pakistan says it killed more than 21 militants and no civilians."),
        row("Violence", "UCDP deaths in Afghanistan, 2022, low to high", year[2022]["low"], year[2022]["high"], "UCDP low",
            "UCDP high", "deaths"),
        row("Violence", "UCDP deaths in Afghanistan, 2025, low to high", year[2025]["low"], year[2025]["high"], "UCDP low",
            "UCDP high", "deaths"),
        row("Violence", "UCDP deaths, 2025, first count and final count", d["revisions"]["total"]["final_deaths"],
            d["revisions"]["total"]["first_deaths"], "UCDP GED 26.1", "UCDP candidate files", "deaths"),
        row("Aid", "Money recorded for the 2026 plan", d["aid"]["range_2026"]["other_usd"], d["aid"]["range_2026"]["fts_usd"],
            "humanitarianaction.info, 24 December 2026", "OCHA FTS, 24 December 2026", "US dollars"),
        row("Returns", "Returns from Pakistan in 2026", 738_100, 846_041, "UNHCR, to 11 December",
            "Pakistani side, to 5 December", "crossings", "The dates differ by days."),
        row("Returns", "Crossings from Iran on 4 July 2025", 40_000, 51_000, "UNHCR recap, February 2026", "IOM, July 2025", "crossings"),
        row("Education", "Girls kept out of secondary school, 2026", 2_400_000, 2_600_000, "UNESCO, August 2026",
            "UNICEF, more than, August 2026", "people", "UNICEF counts girls denied school since 2021."),
        row("Economy", "Economic growth in 2025", 1.9, 4.8, "UNDP, May 2026", "World Bank, November 2026", "percent"),
        row("Economy", "Population in 2026", 48_595_633, 50_489_104, "OCHA and UNFPA, the aid plan figure",
            "World Bank and IPC", "people"),
        row("Opium", "Hectares of poppy, 2026, interval", 31_700, 61_200, "UNODC lower bound", "UNODC upper bound", "hectares",
            "The authorities dispute the estimate."),
        row("Opium", "Hectares of poppy, 2026, two estimates", 24_000, 43_300, "Taliban authorities, in the UNODC survey", "UNODC", "hectares"),
        row("Opium", "Tons of opium, 2026, interval", 805, 2439, "UNODC lower bound", "UNODC upper bound", "tons"),
        row("Earthquakes", "Dead in Herat, October 2023", 1000, 2445, "Taliban ministry, 13 October, around",
            "Taliban ministry, 8 October", "people", "OCHA gave 1,480 on 27 October."),
        row("Earthquakes", "Dead in Kunar and Nangarhar, August 2025", 1992, 2205, "Joint UN assessment, December 2025",
            "Taliban count, September 2025", "people"),
        row("Conflict with Pakistan", "Civilians killed by militant attacks in Pakistan, 2025", 400, 580, "Pakistan, in the UNAMA paper",
            "PICSS, January 2026", "people", "The Taliban deny hosting the groups Pakistan blames."),
    ]
    return sorted(rows, key=lambda r: -r["ratio"])


def build(raw, done):
    return {"gender": gender(raw),
            "disputes": {"note": "One rule for every row: the same event or period, and a named source at each end. Ordered by highest "
                                 "divided by lowest.", "rows": disputed(done)}}


def main(raw, out):
    done = {n: k.read_json(out / f"{n}.json") for n in ("conflict", "revisions", "aid")}
    for name, obj in build(raw, done).items():
        k.write_json(out, name + ".json", obj)


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    main(here / "raw", here / "out")
