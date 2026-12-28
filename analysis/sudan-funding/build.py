"""Read raw/ FTS files, write out/*.json and out/plate-N.svg, copy the SVGs to the site. Run: python -I build.py"""
import json
import shutil
from datetime import datetime, timedelta
from pathlib import Path
from xml.sax.saxutils import escape
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # python -I leaves it off the path
import plate_theme  # noqa: E402

HERE = Path(__file__).resolve().parent
RAW, OUT = HERE / "raw", HERE / "out"
PUBLIC = HERE.parents[1] / "public" / "work" / "sudan-funding"

TEXT, TEXT2, RULE, RULE_STRONG = "#ECEEEC", "#C0C5C4", "#2F3334", "#4E5354"
RECORD, METHOD = "#F5B52E", "#7FB2E5"
TOP_DONORS = 8


def data(name):
    return json.loads((RAW / name).read_text(encoding="utf-8"))["data"]


def funding(name, report):
    return data(name)[report]["fundingTotals"]


def million(v):
    return round(v / 1e6, 1)


def percent(part, whole):
    return round(100 * part / whole, 1)


def write_json(name, obj):
    (OUT / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def svg(name, w, h, title, desc, body):
    s = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
        f'font-family="Host Grotesk, system-ui, sans-serif" font-size="13" fill="{TEXT2}">\n'
        f"<title>{escape(title)}</title>\n<desc>{escape(desc)}</desc>\n" + "\n".join(body) + "\n</svg>\n"
    )
    (OUT / name).write_text(plate_theme.apply(s), encoding="utf-8", newline="\n")


def text(x, y, s, fill=TEXT2, anchor="start"):
    return f'<text x="{x:.1f}" y="{y:.1f}" fill="{fill}" text-anchor="{anchor}">{escape(str(s))}</text>'


def rect(x, y, w, h, fill="none", stroke=None):
    s = f' stroke="{stroke}"' if stroke else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"{s}/>'


def bars(name, title, rows, w, value_label, key):
    """Horizontal rows: an outline for the requirement (if any) and a filled bar for the funding reported."""
    peak = max(max(r["funded"], r.get("required") or 0) for r in rows)
    scale = (w - 2) / peak
    body = [rect(0, 6, 10, 10, RECORD), text(16, 16, key)]
    y = 34
    if any(r.get("required") for r in rows):
        body += [rect(0.5, 24.5, 9, 9, stroke=TEXT2), text(16, 34, "asked for")]
        y = 52
    for r in rows:
        body.append(text(0, y + 10, r["label"], TEXT))
        body.append(text(w, y + 10, value_label(r), anchor="end"))
        if r.get("required"):
            body.append(rect(0.5, y + 16.5, r["required"] * scale, 11, stroke=TEXT2))
        body.append(rect(0.5, y + 16.5, max(r["funded"] * scale, 1), 11, RECORD))
        y += 40
    desc = " ".join(f"{r['label']}: {value_label(r)}." for r in rows)
    svg(name, w, y - 6, title, desc, body)


def accessed_us_central(utc):
    """The download time is stored in UTC. The page gives dates in US Central time (UTC-6 in December)."""
    return (datetime.strptime(utc, "%Y-%m-%dT%H:%M:%SZ") - timedelta(hours=6)).strftime("%Y-%m-%d")


def main():
    OUT.mkdir(exist_ok=True)
    plans = {p["id"]: p for p in data("plans.json")}
    provenance = json.loads((OUT / "provenance.json").read_text(encoding="utf-8"))
    ids = {int(p["file"][5:9]): int(p["url"].split("planId=")[1].split("&")[0])
           for p in provenance if p["file"].startswith("plan-")}

    years = []
    for year, plan in sorted(ids.items()):
        required = plans[plan]["revisedRequirements"]
        funded = funding(f"plan-{year}.json", "report3")["total"]
        years.append({"year": year, "plan_id": plan, "required": required, "funded": funded,
                      "required_musd": million(required), "funded_musd": million(funded),
                      "percent": percent(funded, required)})
    write_json("years.json", years)

    sectors_data = data("sectors-2025.json")
    asked = {o["id"]: o["revisedRequirements"] for o in sectors_data["requirements"]["objects"] if "id" in o}
    group = sectors_data["report3"]["fundingTotals"]["objects"][0]
    single = {o.get("id"): o for o in group["singleFundingObjects"]}
    names = {o["id"]: o["name"] for o in sectors_data["requirements"]["objects"] if "id" in o}
    sectors = []
    for key, required in asked.items():
        funded = int(single[key]["totalFunding"]) if key in single else 0
        sectors.append({"sector": names[key], "required": required, "funded": funded,
                        "required_musd": million(required), "funded_musd": million(funded),
                        "percent": percent(funded, required)})
    sectors.sort(key=lambda s: -s["required"])
    total = sectors_data["report3"]["fundingTotals"]["total"]
    unspecified = sum(o["totalFunding"] for k, o in single.items() if k not in asked)
    shared = group["sharedFundingTotal"]
    write_json("sectors.json", {"rows": sectors, "total": total, "to_one_named_sector": sum(s["funded"] for s in sectors),
                                "sector_not_specified": unspecified, "shared_between_sectors": shared,
                                "total_musd": million(total), "sector_not_specified_musd": million(unspecified),
                                "shared_between_sectors_musd": million(shared)})

    plan2025 = next(y for y in years if y["year"] == 2025)
    group = funding("plan-2025.json", "report1")
    donors = sorted(group["objects"][0]["singleFundingObjects"], key=lambda o: -o["totalFunding"])
    top = [{"donor": o["name"], "funded": o["totalFunding"], "funded_musd": million(o["totalFunding"]),
            "percent": percent(o["totalFunding"], group["total"])} for o in donors[:TOP_DONORS]]
    top_sum = sum(d["funded"] for d in top)
    write_json("donors.json", {"rows": top, "donor_count": len(donors), "total": group["total"],
                               "top_funded": top_sum, "top_percent": percent(top_sum, group["total"]),
                               "top_count": TOP_DONORS, "first_three_percent":
                               percent(sum(d["funded"] for d in top[:3]), group["total"])})

    country = data("country-2025.json")["incoming"]["fundingTotal"]
    write_json("summary.json", {
        "plan_2025": plan2025,
        "plan_2025_required_busd": round(plan2025["required"] / 1e9, 2),
        "plan_2025_funded_busd": round(plan2025["funded"] / 1e9, 2),
        "plan_2025_gap_busd": round((plan2025["required"] - plan2025["funded"]) / 1e9, 2),
        "country_2025": country, "country_2025_busd": round(country / 1e9, 2),
        "outside_plan_2025_musd": million(country - plan2025["funded"]),
        "first_year": years[0]["year"], "last_year": years[-1]["year"], "accessed": accessed_us_central(provenance[0]["accessed_utc"]),
        "lowest_percent_year": min(years[:-1], key=lambda y: y["percent"]),
        "highest_percent_year": max(years[:-1], key=lambda y: y["percent"])})

    year_rows = [{**y, "label": str(y["year"]) + (" (so far)" if y is years[-1] else "")} for y in years]
    sector_rows = [{**s, "label": {"Emergency Shelter and Non-Food Items": "Shelter and household items",
                                   "Coordination & Common Services": "Coordination"}.get(s["sector"], s["sector"])}
                   for s in sectors]
    short = {"United States of America, Government of": "United States",
             "European Commission's Humanitarian Aid and Civil Protection Department": "European Commission (ECHO)",
             "United Kingdom, Government of": "United Kingdom", "Germany, Government of": "Germany",
             "Canada, Government of": "Canada", "France, Government of": "France",
             "Central Emergency Response Fund": "UN emergency fund (CERF)",
             "Saudi Arabia (Kingdom of), Government of": "Saudi Arabia",
             "United States Department of State": "US State Department"}
    donor_rows = [{**d, "label": short.get(d["donor"], d["donor"])} for d in top]

    for narrow in (False, True):
        w, tail = (320, "-narrow") if narrow else (520, "")
        bars(f"plate-1{tail}.svg", "Sudan response plans: asked for and reported funding", year_rows, w,
             lambda r: f"${r['funded_musd']:,.0f}m, {r['percent']:.0f}%", "reported")
        bars(f"plate-2{tail}.svg", "2025 plan by sector: asked for and reported funding", sector_rows, w,
             lambda r: f"{r['percent']:.0f}%", "reported for that sector alone")
        bars(f"plate-3{tail}.svg", "Largest sources of funding to the 2025 plan", donor_rows, w,
             lambda r: f"${r['funded_musd']:,.0f}m", "reported")

    PUBLIC.mkdir(parents=True, exist_ok=True)
    for f in OUT.glob("plate-*.svg"):
        shutil.copyfile(f, PUBLIC / f.name)
        print(f.name, f.read_text(encoding="utf-8").split('viewBox="')[1].split('"')[0])
    print((OUT / "summary.json").read_text(encoding="utf-8"))
    print((OUT / "sectors.json").read_text(encoding="utf-8"))
    print((OUT / "donors.json").read_text(encoding="utf-8"))
    for y in years:
        print(y["year"], y["required_musd"], y["funded_musd"], y["percent"])


if __name__ == "__main__":
    main()
