"""Read raw/ UCDP files, write out/*.json and out/plate-N.svg, copy the SVGs to the site. Run: python -I build.py"""
import csv
import io
import json
import shutil
import zipfile
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # python -I leaves it off the path
import plate_theme  # noqa: E402

HERE = Path(__file__).resolve().parent
RAW, OUT = HERE / "raw", HERE / "out"
PUBLIC = HERE.parents[1] / "public" / "work" / "sudan-conflict"

SUDAN, SOUTH_SUDAN = "625", "626"  # Gleditsch-Ward numbers in country_id
WAR_START = "2023-04-15"
STUDY_END = "2024-06-04"  # last day covered by the Khartoum mortality study
UNIT = 1000  # deaths per square in plate 2
TYPES = {"1": "State-based", "2": "Non-state", "3": "One-sided"}
COARSE_WHERE, COARSE_DATE = 4, 3  # where_prec / date_prec thresholds (GED codebook)

TEXT, TEXT2, RULE, RULE_STRONG, BAND = "#ECEEEC", "#C0C5C4", "#2F3334", "#4E5354", "#232627"
RECORD, METHOD, IMAGE = "#F5B52E", "#7FB2E5", "#F07C90"
BASEMAP = "ne_50m_admin_0_countries.geojson"  # Natural Earth, public domain; see fetch_basemap.py
# Towns are placed where UCDP itself puts exact-precision events with these place names (where_coordinates).
TOWNS = {"El Fasher": "Al Fashir town", "Khartoum": "Khartoum city", "El Geneina": "El Geneina town"}


def read_ged():
    with zipfile.ZipFile(RAW / "ged261-csv.zip") as z:
        with z.open(z.namelist()[0]) as f:
            return list(csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")))


def read_candidate():
    """Both 2026 files; where an event id is in both, the later monthly file wins."""
    rows = {}
    for name in ("GEDEvent_v26_01_26_09.csv", "GEDEvent_v26_0_10.csv"):
        with open(RAW / name, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                if r["country_id"] == SUDAN:
                    rows[r["id"]] = r
    return list(rows.values())


def totals(rows):
    return {"events": len(rows), **{k: sum(int(r[k]) for r in rows) for k in ("best", "low", "high")}}


NO_STATE = "No state recorded"


def state_name(adm1):
    return adm1.removesuffix(" state") if adm1 else NO_STATE


def write_json(name, obj):
    (OUT / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def n(v):
    return f"{v:,}"


def svg(name, w, h, title, desc, body):
    s = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
        f'font-family="Host Grotesk, system-ui, sans-serif" font-size="13" fill="{TEXT2}">\n'
        f"<title>{escape(title)}</title>\n<desc>{escape(desc)}</desc>\n" + "\n".join(body) + "\n</svg>\n"
    )
    (OUT / name).write_text(plate_theme.apply(s), encoding="utf-8", newline="\n")


def text(x, y, s, fill=TEXT2, anchor="start", size=13):
    return f'<text x="{x:.1f}" y="{y:.1f}" fill="{fill}" text-anchor="{anchor}" font-size="{size}">{escape(s)}</text>'


def line(x1, y1, x2, y2, stroke=RULE_STRONG):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}"/>'


def rect(x, y, w, h, fill="none", stroke=None):
    s = f' stroke="{stroke}"' if stroke else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"{s}/>'


def inset(body, x0, y0, w, h, years):
    """A small panel with 1989-2022 drawn on its own scale, because 2025 flattens every earlier year."""
    peak = max(d["high"] for d in years)
    top_value = (peak // 10000 + 1) * 10000
    left, bottom, top = 34, 20, 22
    base, sy = y0 + h - bottom, (h - bottom - top) / top_value
    body.append(rect(x0, y0, w, h, BAND, RULE_STRONG))
    body.append(text(x0 + 6, y0 + 15, "1989–2022 at a larger scale", TEXT, size=12))
    for v in range(0, top_value + 1, 10000):
        y = base - v * sy
        body += [line(x0 + left, y, x0 + w - 4, y, RULE), text(x0 + left - 4, y + 4, f"{v // 1000}k", anchor="end", size=11)]
    slot = (w - left - 8) / len(years)
    for i, d in enumerate(years):
        x, cx = x0 + left + i * slot, x0 + left + i * slot + slot / 2
        body.append(rect(x + 0.5, base - d["best"] * sy, slot - 1, d["best"] * sy, RECORD))
        body.append(line(cx, base - d["high"] * sy, cx, base - d["low"] * sy, TEXT))
        if d["year"] in (1989, 2000, 2010, 2022):
            body.append(text(cx, base + 14, str(d["year"]), anchor="middle", size=11))


def plate_years(yearly, prelim, narrow=False):
    """narrow: the same plate laid out 320 wide for phones, so its text is not scaled down."""
    w, h, left, top, bottom = (320, 352, 40, 56, 34) if narrow else (520, 330, 52, 34, 34)
    base = h - bottom
    peak = max([y["high"] for y in yearly] + [prelim["high"]])
    step = 10000 if peak <= 60000 else 20000 if peak <= 120000 else 50000
    top_value = (peak // step + 1) * step
    sy = (base - top) / top_value
    slot = (w - left - 4) / (len(yearly) + 1)
    body = []
    for v in range(0, top_value + 1, step):
        y = base - v * sy
        body += [line(left, y, w, y, RULE), text(left - 6, y + 4, f"{v // 1000}k", anchor="end")]
    for i, d in enumerate(yearly + [prelim]):
        x = left + i * slot
        cx = x + slot / 2
        if d is prelim:
            body.append(rect(x + 1.5, base - d["best"] * sy, slot - 3, d["best"] * sy, stroke=RECORD))
        else:
            body.append(rect(x + 1, base - d["best"] * sy, slot - 2, d["best"] * sy, RECORD))
        body.append(line(cx, base - d["high"] * sy, cx, base - d["low"] * sy, TEXT))
        if d["year"] in ((1989, 2000, 2010) if narrow else (1989, 2000, 2010, 2020)):
            body.append(text(cx, base + 20, str(d["year"]), anchor="middle"))
    body.append(text(w, base + 20, "2026*", anchor="end"))
    early = [d for d in yearly if d["year"] <= 2022]
    if narrow:
        body += [text(0, 14, "deaths per year: bar = best"), text(0, 30, "line = low to high"),
                 text(w, 46, "* preliminary, Jan-Oct", anchor="end")]
        inset(body, 0, h + 8, w, 130, early)
        h += 138
    else:
        body.append(text(left, 14, "deaths per year: bar = best, line = low to high"))
        body.append(text(w, 30, "* preliminary, Jan-Oct", anchor="end"))
        inset(body, left + 12, top + 14, 250, 118, early)
    desc = "; ".join(f"{d['year']}: best {n(d['best'])}, range {n(d['low'])} to {n(d['high'])}" for d in yearly)
    desc += f"; 2026 preliminary, January to October: best {n(prelim['best'])}, range {n(prelim['low'])} to {n(prelim['high'])}."
    desc += " A small panel redraws 1989 to 2022 on its own scale."
    svg("plate-1-narrow.svg" if narrow else "plate-1.svg", w, h, "Deaths in organised violence in Sudan, 1989-2025", desc, body)


def plate_types(by_type, narrow=False):
    w, per_row, size, gap = (320, 20, 10, 3) if narrow else (520, 25, 10, 3)
    body = [f'<rect x="0" y="4" width="10" height="10" fill="#7F8789"/>', text(16, 14, f"= {n(UNIT)} deaths (best estimate)")]
    y = 46
    colours = {"State-based": RECORD, "Non-state": METHOD, "One-sided": IMAGE}
    for d in sorted(by_type, key=lambda d: -d["best"]):
        body.append(text(0, y, d["type"], TEXT))
        body.append(text(w, y, f"{n(d['best'])} ({n(d['low'])}-{n(d['high'])})", TEXT, "end"))
        y += 10
        units = d["best"] / UNIT
        count = int(units) + (1 if d["best"] % UNIT else 0)
        for i in range(count):
            share = min(1.0, units - i)
            body.append(rect((i % per_row) * (size + gap), y + (i // per_row) * (size + gap), size * share, size, colours[d["type"]]))
        y += ((count - 1) // per_row + 1) * (size + gap) + 34
    desc = " ".join(f"{d['type']}: best {n(d['best'])}, low {n(d['low'])}, high {n(d['high'])}." for d in by_type)
    svg("plate-2-narrow.svg" if narrow else "plate-2.svg", w, y - 16, "By type of violence since 15 April 2023", desc, body)


def plate_states(states, narrow=False):
    w, left, row, right = (320, 142, 26, 56) if narrow else (520, 148, 26, 62)
    top = 30
    scale = (w - left - right) / max(d["high"] for d in states)
    body = [text(0 if narrow else left, 14, "bar = best, line = low to high")]
    for i, d in enumerate(states):
        y = top + i * row
        mid = y + 9
        body.append(text(left - 8, y + 14, d["state"], TEXT, "end"))
        body.append(rect(left, y + 2, d["best"] * scale, 14, RECORD))
        lo, hi = left + d["low"] * scale, left + d["high"] * scale
        body += [line(lo, mid, hi, mid, TEXT), line(lo, mid - 4, lo, mid + 4, TEXT), line(hi, mid - 4, hi, mid + 4, TEXT)]
        body.append(text(w, y + 14, n(d["best"]), anchor="end"))
    desc = " ".join(f"{d['state']}: best {n(d['best'])}, range {n(d['low'])} to {n(d['high'])}." for d in states)
    svg("plate-3-narrow.svg" if narrow else "plate-3.svg", w, top + len(states) * row + 4, "Recorded deaths by state since 15 April 2023", desc, body)


def read_basemap():
    """Sudan's outline and the other countries drawn around it, from the Natural Earth file in raw/."""
    data = json.loads((RAW / BASEMAP).read_text(encoding="utf-8"))
    out = {}
    for f in data["features"]:
        g = f["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        out[f["properties"]["ADMIN"]] = polys  # each polygon: [outer ring, holes...]; ring = [[lon, lat], ...]
    return out


def inside(lon, lat, ring):
    """Ray casting: is the point inside the ring?"""
    hit = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        if (y1 > lat) != (y2 > lat) and lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit


def inside_country(lon, lat, polys):
    return any(inside(lon, lat, p[0]) and not any(inside(lon, lat, h) for h in p[1:]) for p in polys)


def towns_from(sudan_rows):
    """Where UCDP puts events at each named town (exact precision); the label sits on that point."""
    out = {}
    for label, place in TOWNS.items():
        rows = [r for r in sudan_rows if r["where_prec"] == "1" and r["where_coordinates"] == place]
        spots = {(float(r["longitude"]), float(r["latitude"])) for r in rows}
        assert len(spots) == 1, (label, spots)
        lon, lat = spots.pop()
        out[label] = {"place_in_ucdp": place, "events_at_exact_precision": len(rows), "lon": lon, "lat": lat}
    return out


def path_d(ring, px, py):
    pts, last = [], None
    for lon, lat in ring:
        x, y = round(px(lon), 1), round(py(lat), 1)
        if (x, y) != last:
            pts.append((x, y))
            last = (x, y)
    return "M" + "L".join(f"{x:g} {y:g}" for x, y in pts) + "Z"


def plate_points(points, box, count, basemap, towns, narrow=False):
    w, pad, r = (320, 40, 2.2) if narrow else (520, 40, 3)
    lon0, lon1, lat0, lat1 = box
    scale = (w - 2 * pad) / (lon1 - lon0)  # same pixels per degree on both axes
    h = int((lat1 - lat0) * scale + 2 * pad)
    px = lambda lon: pad + (lon - lon0) * scale
    py = lambda lat: h - pad - (lat - lat0) * scale
    body = []
    for lon in range(int(lon0 // 5 + 1) * 5, int(lon1) + 1, 5):
        body += [line(px(lon), pad, px(lon), h - pad, RULE), text(px(lon), h - pad + 18, f"{lon}°E", anchor="middle")]
    for lat in range(int(lat0 // 5 + 1) * 5, int(lat1) + 1, 5):
        body += [line(pad, py(lat), w - pad, py(lat), RULE), text(pad - 6, py(lat) + 4, f"{lat}°N", anchor="end")]
    # Neighbours as outlines, Sudan as a filled area, all clipped to the plotting box.
    body.append(f'<clipPath id="box"><rect x="{pad}" y="{pad}" width="{w - 2 * pad}" height="{h - 2 * pad}"/></clipPath>')
    body.append('<g clip-path="url(#box)">')
    for name, polys in sorted(basemap.items(), key=lambda kv: kv[0] == "Sudan"):
        for poly in polys:
            xs = [p[0] for p in poly[0]]
            ys = [p[1] for p in poly[0]]
            if max(xs) < lon0 or min(xs) > lon1 or max(ys) < lat0 or min(ys) > lat1:
                continue
            d = " ".join(path_d(ring, px, py) for ring in poly)
            if name == "Sudan":
                body.append(f'<path d="{d}" fill="{BAND}" stroke="{RULE_STRONG}" stroke-width="1.2" fill-rule="evenodd"/>')
            else:
                body.append(f'<path d="{d}" fill="none" stroke="{RULE}" stroke-width="1"/>')
    body.append("</g>")
    body += [f'<circle cx="{px(x):.1f}" cy="{py(y):.1f}" r="{r}" fill="{RECORD}" fill-opacity="0.35"/>' for x, y in points]
    # Labels sit beside each ring so they stay inside the box on a phone too.
    places = {"El Geneina": (-6, 20, "start"), "El Fasher": (8, -8, "start"), "Khartoum": (8, 16, "start")}
    for label, t in towns.items():
        x, y = px(t["lon"]), py(t["lat"])
        dx, dy, anchor = places[label]
        body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="none" stroke="{TEXT}" stroke-width="1.5"/>')
        body.append(text(x + dx, y + dy, label, TEXT, anchor))
    if narrow:
        body += [text(0, 14, f"{n(count)} recorded events,"), text(0, 30, "one dot each")]
    else:
        body.append(text(pad, 18, f"{n(count)} recorded events, one dot each"))
    body.append(text(w, h - 4, "Boundaries: Natural Earth. For orientation only.", anchor="end", size=10 if narrow else 11))
    desc = (f"Scatter of the coordinates of {n(count)} events recorded in Sudan from 15 April 2023 to the end of 2025, on an outline "
            "of Sudan with El Fasher, Khartoum and El Geneina marked. Dots have one size and do not show deaths. "
            "Coarsely located events sit on a representative point of an area.")
    svg("plate-4-narrow.svg" if narrow else "plate-4.svg", w, h, "Recorded event locations since 15 April 2023", desc, body)


def main():
    ged = read_ged()
    sudan = [r for r in ged if r["country_id"] == SUDAN]
    south = sum(1 for r in ged if r["country_id"] == SOUTH_SUDAN)
    cand = read_candidate()
    print(f"GED rows: Sudan ({SUDAN}) {len(sudan)}, South Sudan ({SOUTH_SUDAN}) {south}")

    years = sorted({int(r["year"]) for r in sudan})
    yearly = []
    for year in range(years[0], years[-1] + 1):
        rows = [r for r in sudan if int(r["year"]) == year]
        yearly.append({"year": year, **totals(rows),
                       "by_type": {TYPES[k]: totals([r for r in rows if r["type_of_violence"] == k]) for k in TYPES}})
    last_month = max(r["date_start"] for r in cand)[:7]
    prelim = {"year": 2026, "status": "preliminary", "first_date": min(r["date_start"] for r in cand)[:10],
              "last_month": last_month, **totals(cand),
              "code_status": dict(Counter(r["code_status"] for r in cand))}

    war = [r for r in sudan if r["date_start"][:10] >= WAR_START]
    by_type = [{"type": TYPES[k], **totals([r for r in war if r["type_of_violence"] == k])} for k in TYPES]

    names = {state_name(r["adm_1"]) for r in war}
    states = [{"state": s, **totals([r for r in war if state_name(r["adm_1"]) == s])} for s in names]
    unknown = [d for d in states if d["state"] == NO_STATE]
    named = sorted((d for d in states if d["state"] != NO_STATE), key=lambda d: (-d["best"], d["state"]))
    top, rest = named[:10], named[10:]
    top += unknown  # its own row, never ranked among the named states
    top.append({"state": "All other states", **{k: sum(d[k] for d in rest) for k in ("events", "best", "low", "high")}})

    coarse_where = sum(1 for r in war if int(r["where_prec"]) >= COARSE_WHERE)
    coarse_date = sum(1 for r in war if int(r["date_prec"]) >= COARSE_DATE)
    precision = {
        "events_since_war_start": len(war),
        "where_prec_4_or_more": coarse_where,
        "where_prec_4_or_more_percent": round(100 * coarse_where / len(war), 1),
        "date_prec_3_or_more": coarse_date,
        "date_prec_3_or_more_percent": round(100 * coarse_date / len(war), 1),
    }

    # The two largest records since the war began: they move the totals, so report them on their own.
    big = sorted(war, key=lambda r: -int(r["best"]))[:2]
    big_block = {
        "events": [{"date_start": r["date_start"][:10], "date_end": r["date_end"][:10], "state": state_name(r["adm_1"]),
                    "district": r["adm_2"].removesuffix(" district"), "type": TYPES[r["type_of_violence"]],
                    **{k: int(r[k]) for k in ("best", "low", "high", "date_prec", "event_clarity")}} for r in big],
        **{k: sum(int(r[k]) for r in big) for k in ("best", "low", "high")},
        "share_of_best_percent": round(100 * sum(int(r["best"]) for r in big) / sum(int(r["best"]) for r in war), 1),
        "other_records": totals([r for r in war if r not in big]),
    }

    pre = [d for d in yearly if d["year"] < 2023]
    peak_pre = max(pre, key=lambda d: d["best"])
    summary = {
        "release": "UCDP GED 26.1",
        "rows_sudan": len(sudan),
        "rows_south_sudan": south,
        "first_year": years[0],
        "last_year": years[-1],
        "all_years": totals(sudan),
        "since_war_start": {"from": WAR_START, **totals(war)},
        "highest_year_before_2023": {k: peak_pre[k] for k in ("year", "best", "low", "high")},
        "rows_with_best_outside_low_high": sum(1 for r in sudan if not int(r["low"]) <= int(r["best"]) <= int(r["high"])),
        "two_largest_records": big_block,
        "preliminary_2026": prelim,
        "definitions": {"deaths_per_year_threshold": 25, "coarse_where_prec": COARSE_WHERE,
                        "coarse_date_prec": COARSE_DATE, "deaths_per_square": UNIT, "states_listed": 10},
    }

    # The window of a published mortality estimate for Khartoum State, so the two can be read side by side.
    window = [r for r in sudan if WAR_START <= r["date_start"][:10] <= STUDY_END]
    write_json("window.json", {"from": WAR_START, "to": STUDY_END, "sudan": totals(window),
                               "khartoum": totals([r for r in window if state_name(r["adm_1"]) == "Khartoum"])})

    basemap = read_basemap()
    towns = towns_from(war)
    sudan_polys = basemap["Sudan"]
    for label, t in towns.items():
        assert inside_country(t["lon"], t["lat"], sudan_polys), label
    outside = sum(1 for r in war if not inside_country(float(r["longitude"]), float(r["latitude"]), sudan_polys))
    write_json("towns.json", {"source": "UCDP GED 26.1 where_coordinates, where_prec 1", "towns": towns,
                              "events_since_war_start": len(war), "events_outside_outline": outside})
    pts = [(float(r["longitude"]), float(r["latitude"])) for r in war]
    lons = [float(r["longitude"]) for r in sudan]
    lats = [float(r["latitude"]) for r in sudan]

    OUT.mkdir(exist_ok=True)
    write_json("summary.json", summary)
    write_json("yearly.json", yearly)
    write_json("adm1.json", {"since": WAR_START, "rows": top, "by_type": by_type})
    write_json("precision.json", precision)
    for narrow in (False, True):
        plate_years(yearly, prelim, narrow)
        plate_types(by_type, narrow)
        plate_states(top, narrow)
        plate_points(pts, (min(lons), max(lons), min(lats), max(lats)), len(war), basemap, towns, narrow)

    PUBLIC.mkdir(parents=True, exist_ok=True)
    for f in OUT.glob("plate-*.svg"):
        shutil.copy(f, PUBLIC / f.name)
    print(json.dumps({"summary": summary, "by_type": by_type, "states": top, "precision": precision}, indent=1))
    for d in yearly[-8:]:
        print(d["year"], d["events"], d["best"], d["low"], d["high"])


if __name__ == "__main__":
    main()
