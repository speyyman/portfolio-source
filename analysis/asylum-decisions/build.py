"""Read raw/, write out/rates.json, out/summary.json and two plates. Run: python -I build.py"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import plate_kit as k  # noqa: E402

ORIGINS = {"AFG": "Afghanistan", "SDN": "Sudan"}
YEARS = range(2019, 2026)
MINIMUM = 1000  # decisions in a year before a host country gets a rate
SHORT = {"United Kingdom of Great Britain and Northern Ireland": "United Kingdom", "Netherlands (Kingdom of the)": "Netherlands"}
FIELDS = {"recognized": "dec_recognized", "other": "dec_other", "rejected": "dec_rejected", "closed": "dec_closed"}


def load():
    rows = []
    for path in sorted((HERE / "raw").glob("*.json")):
        rows += json.loads(path.read_text(encoding="utf-8"))["items"]
    return rows


def wilson(hits, n, z=1.96):
    """95% Wilson score interval for a share, as two fractions."""
    p, d = hits / n, 1 + z * z / n
    centre, half = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (centre - half) / d, (centre + half) / d


def record(counts):
    decided = counts["recognized"] + counts["other"] + counts["rejected"]
    protected = counts["recognized"] + counts["other"]
    low, high = wilson(protected, decided)
    return {**counts, "decided": decided, "rate": round(100 * protected / decided, 1),
            "status_rate": round(100 * counts["recognized"] / decided, 1),
            "low": round(100 * low, 1), "high": round(100 * high, 1)}


def rates(rows):
    """First-instance decisions counted in persons only, so nobody is counted again on appeal."""
    out = {}
    for coo in ORIGINS:
        out[coo] = {}
        for year in YEARS:
            by_country = {}
            for r in rows:
                if r["coo_iso"] == coo and r["year"] == year and r["dec_level"] == "FI" and r["dec_pc"] == "P":
                    c = by_country.setdefault(SHORT.get(r["coa_name"], r["coa_name"]), dict.fromkeys(FIELDS, 0))
                    for name, field in FIELDS.items():
                        c[name] += int(r[field] or 0)  # some counts arrive as text
            total = {name: sum(c[name] for c in by_country.values()) for name in FIELDS}
            countries = {name: record(c) for name, c in by_country.items()
                         if c["recognized"] + c["other"] + c["rejected"] >= MINIMUM}
            out[coo][str(year)] = {"all": record(total), "countries": dict(sorted(countries.items(), key=lambda i: -i[1]["decided"]))}
    return out


def other_levels(rows):
    """Decisions at levels other than first instance, in persons, for the same countries and years. They are not in the rates."""
    out = {}
    for r in rows:
        if r["coo_iso"] in ORIGINS and r["year"] in YEARS and r["dec_level"] != "FI" and r["dec_pc"] == "P":
            c = out.setdefault(r["coo_iso"], {}).setdefault(str(r["year"]), {}).setdefault(
                SHORT.get(r["coa_name"], r["coa_name"]), {}).setdefault(r["dec_level"], dict.fromkeys(FIELDS, 0))
            for name, field in FIELDS.items():
                c[name] += int(r[field] or 0)
    return out


def plate_latest(data, narrow):
    w, label_w = (320, 108) if narrow else (560, 150)
    left, right, y, row = label_w, w - 44, 46, 26
    sx = lambda v: left + v / 100 * (right - left)
    body = [k.rect(0, 4, 10, 10, k.RECORD), k.text(16, 14, "refugee status"), k.rect(140 if narrow else 150, 4, 10, 10, k.METHOD),
            k.text(156 if narrow else 166, 14, "other protection")]
    desc = []
    for coo, name in ORIGINS.items():
        block = data[coo]["2025"]
        body.append(k.text(0, y, f"From {name}, 2025", k.TEXT, size=15))
        y += 12
        for country, r in [("All countries", block["all"])] + list(block["countries"].items()):
            body += [k.text(0, y + 13, country, size=12 if narrow else 13),
                     k.rect(left, y + 3, right - left, 12, k.BAND),
                     k.rect(left, y + 3, sx(r["status_rate"]) - left, 12, k.RECORD),
                     k.rect(sx(r["status_rate"]), y + 3, sx(r["rate"]) - sx(r["status_rate"]), 12, k.METHOD),
                     k.text(w, y + 13, f"{r['rate']:.1f}%", k.TEXT, "end")]
            y += row
            desc.append(f"{name} in {country}: {r['rate']}% of {r['decided']:,} decisions.")
        y += 24
    k.svg(HERE, "latest-narrow.svg" if narrow else "latest.svg", w, y - 16, "Protection rate at first decision in 2025", " ".join(desc), body)


def plate_trend(data, narrow):
    countries = list(data["AFG"]["2025"]["countries"])[:6]
    w, cols = (320, 2) if narrow else (600, 3)
    pw, ph = w // cols, 150
    body, desc = [], []
    for n, country in enumerate(countries):
        x0, y0 = (n % cols) * pw, (n // cols) * ph
        left, right, top, bottom = x0 + 30, x0 + pw - 16, y0 + 30, y0 + ph - 26
        sy = lambda v: bottom - v / 100 * (bottom - top)
        sx = lambda year: left + (year - YEARS[0]) * (right - left) / (len(YEARS) - 1)
        body.append(k.text(x0, y0 + 16, country, k.TEXT))
        for v in (0, 50, 100):
            body += [k.line(left, sy(v), right, sy(v), k.RULE), k.text(left - 5, sy(v) + 4, v, anchor="end", size=11)]
        body.append(k.line(sx(2021), top, sx(2021), bottom, k.RULE_STRONG))
        points = [(year, data["AFG"][str(year)]["countries"].get(country)) for year in YEARS]
        for (ya, a), (yb, b) in zip(points, points[1:]):
            if a and b:
                body.append(k.line(sx(ya), sy(a["rate"]), sx(yb), sy(b["rate"]), k.RECORD, 2))
        body += [k.dot(sx(year), sy(r["rate"]), 3, k.RECORD) for year, r in points if r]
        body += [k.text(left, bottom + 17, YEARS[0], size=11), k.text(right, bottom + 17, YEARS[-1], anchor="end", size=11)]
        desc.append(f"{country}: " + ", ".join(f"{year} {r['rate']}%" for year, r in points if r) + ".")
    k.svg(HERE, "trend-narrow.svg" if narrow else "trend.svg", w, ph * math.ceil(len(countries) / cols),
          "Protection rate for people from Afghanistan, by year", " ".join(desc) + " The upright line marks 2021.", body)


def summary(data):
    biggest = list(data["AFG"]["2025"]["countries"])[:6]
    widest = {coo: {"lowest": min((r["rate"], c) for c, r in data[coo]["2025"]["countries"].items()),
                    "highest": max((r["rate"], c) for c, r in data[coo]["2025"]["countries"].items())} for coo in ORIGINS}
    return {"minimum": MINIMUM, "widest_2025": widest,
            "all": {coo: {y: data[coo][y]["all"] for y in data[coo]} for coo in ORIGINS},
            "afghans": {c: {y: data["AFG"][y]["countries"][c]["rate"] for y in data["AFG"] if c in data["AFG"][y]["countries"]} for c in biggest},
            "rounded": sorted({round(r[key]) for key in ("rate", "status_rate") for coo in data.values() for y in coo.values()
                               for r in [y["all"], *y["countries"].values()]})}


def main():
    data = rates(load())
    k.write_json(HERE, "rates.json", data)
    k.write_json(HERE, "summary.json", summary(data))
    k.write_json(HERE, "other_levels.json", other_levels(load()))
    for narrow in (False, True):
        plate_latest(data, narrow)
        plate_trend(data, narrow)


if __name__ == "__main__":
    main()
