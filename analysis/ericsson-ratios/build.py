"""Read raw/, write out/ratios.json and the plate. Run: python -I build.py"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import plate_kit as k  # noqa: E402

PAGE = "ericsson-due-diligence"
YEARS = range(2015, 2026)
COMPANIES = {"ericsson": ("Ericsson", "SEK", k.RECORD), "nokia": ("Nokia", "EUR", k.METHOD)}
# Nokia reports revenue under the older tag up to 2015 and the newer one from 2016.
REVENUE = ("RevenueFromContractsWithCustomers", "Revenue")
MEASURES = {"gross": ("Gross margin", "GrossProfit"), "research": ("Research and development", "ResearchAndDevelopmentExpense"),
            "operating": ("Operating margin", "ProfitLossFromOperatingActivities"),
            "cash": ("Operating cash flow", "CashFlowsFromUsedInOperatingActivities")}


def annual(facts, tags, unit):
    """{year: fact}, calendar years from 20-F filings; the latest filing wins, and the first tag named."""
    best = {}
    for tag in reversed(tags):
        found = {}
        for f in facts.get(tag, {}).get("units", {}).get(unit, []):
            y = f["end"][:4]
            if f["form"] in ("20-F", "20-F/A") and f.get("fp") == "FY" and f.get("start") == f"{y}-01-01" and f["end"] == f"{y}-12-31":
                if int(y) not in found or f["filed"] > found[int(y)]["filed"]:
                    found[int(y)] = f
        best.update(found)
    return best


def ratios():
    out = {}
    for key, (name, unit, _) in COMPANIES.items():
        facts = json.loads((HERE / "raw" / f"{key}.json").read_text(encoding="utf-8"))["facts"]["ifrs-full"]
        revenue = annual(facts, REVENUE if key == "nokia" else ("Revenue",), unit)
        series = {m: annual(facts, (tag,), unit) for m, (_, tag) in MEASURES.items()}
        rows = []
        for y in YEARS:
            row = {"year": y, "revenue": revenue[y]["val"], "revenue_accn": revenue[y]["accn"]}
            for m in MEASURES:
                f = series[m].get(y)
                if f:
                    value = abs(f["val"]) if m == "research" else f["val"]
                    row[m] = {"value": f["val"], "accn": f["accn"], "percent": round(100 * value / revenue[y]["val"], 1)}
            rows.append(row)
        out[key] = {"name": name, "unit": unit, "rows": rows}
    return out


def plate(data, narrow):
    name = "ratios-narrow.svg" if narrow else "ratios.svg"
    w, cols = (320, 1) if narrow else (600, 2)
    pw, ph = w // cols, 190
    body = [k.rect(0, 4, 10, 10, k.RECORD), k.text(16, 14, "Ericsson"), k.rect(100, 4, 10, 10, k.METHOD), k.text(116, 14, "Nokia")]
    for n, (m, (label, _)) in enumerate(MEASURES.items()):
        x0, y0 = (n % cols) * pw, 26 + (n // cols) * ph
        values = [r[m]["percent"] for c in data.values() for r in c["rows"] if m in r]
        lo, hi = min(0, 10 * (min(values) // 10)), 10 * (max(values) // 10 + 1)
        left, right, top, bottom = x0 + 32, x0 + pw - 14, y0 + 30, y0 + ph - 28
        sy = lambda v: bottom - (v - lo) * (bottom - top) / (hi - lo)
        sx = lambda y: left + (y - YEARS[0]) * (right - left) / (len(YEARS) - 1)
        body.append(k.text(x0, y0 + 18, f"{label}, % of revenue", k.TEXT))
        for v in (lo, 0, hi) if lo < 0 else (0, hi / 2, hi):
            body += [k.line(left, sy(v), right, sy(v), k.RULE_STRONG if v == 0 else k.RULE), k.text(left - 5, sy(v) + 4, f"{v:g}", anchor="end", size=12)]
        for key, (_, _, colour) in COMPANIES.items():
            pts = [(sx(r["year"]), sy(r[m]["percent"])) for r in data[key]["rows"] if m in r]
            body.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="{colour}" stroke-width="2"/>')
            body += [k.dot(x, y, 2.5, colour) for x, y in pts]
        body += [k.text(left, bottom + 18, str(YEARS[0]), size=12), k.text(right, bottom + 18, str(YEARS[-1]), anchor="end", size=12)]
    desc = " ".join(f"{c['name']} {label.lower()}: " + ", ".join(f"{r['year']} {r[m]['percent']}" for r in c["rows"] if m in r) + "."
                    for c in data.values() for m, (label, _) in MEASURES.items())
    k.svg(HERE, name, w, 26 + ph * (len(MEASURES) // cols), "Ericsson and Nokia, four measures as a share of revenue", desc, body, PAGE)


def summary(data):
    out = {}
    for key, c in data.items():
        for m in MEASURES:
            vals = [(r[m]["percent"], r["year"]) for r in c["rows"] if m in r]
            out[f"{key}_{m}"] = {"first": vals[0], "last": vals[-1], "low": min(vals), "high": max(vals),
                                 "median": sorted(v for v, _ in vals)[len(vals) // 2]}
    out["years_ericsson_gross_below_nokia"] = [a["year"] for a, b in zip(data["ericsson"]["rows"], data["nokia"]["rows"])
                                              if a["gross"]["percent"] < b["gross"]["percent"]]
    return out


def main():
    data = ratios()
    k.write_json(HERE, "ratios.json", data)
    k.write_json(HERE, "summary.json", summary(data))
    plate(data, False)
    plate(data, True)


if __name__ == "__main__":
    main()
