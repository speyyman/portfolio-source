"""Opium poppy by province (UNODC, Afghanistan Opium Survey 2026, tables 1 and 2 and annex 2). Figure 8."""
import json
import zipfile
from pathlib import Path

import afghan_kit as k

YEARS = [2021, 2022, 2023, 2024, 2025, 2026]
F = None  # the survey prints "poppy-free": under 100 hectares
# province: (region, hectares for each year). Spellings follow the OCHA boundary file.
TABLE = {
    "Bamyan": ("Central", F, F, F, F, F, F), "Daykundi": ("Central", 792, 837, F, F, F, 321),
    "Kabul": ("Central", 216, 216, F, F, F, F), "Kapisa": ("Central", 216, 184, F, F, F, F),
    "Logar": ("Central", F, F, F, F, F, F), "Panjsher": ("Central", F, F, F, F, F, F),
    "Parwan": ("Central", F, F, F, F, F, F), "Maidan Wardak": ("Central", F, F, F, F, F, F),
    "Kunar": ("Eastern", 626, 822, 364, 238, 252, 205), "Laghman": ("Eastern", 987, 1102, 435, 290, F, 102),
    "Nangarhar": ("Eastern", 2027, 5241, 530, F, F, 197), "Nuristan": ("Eastern", F, F, F, F, F, F),
    "Badakhshan": ("North-eastern", 3561, 4305, 1573, 7408, 6639, 29482), "Baghlan": ("North-eastern", 188, 615, F, F, F, F),
    "Kunduz": ("North-eastern", F, F, F, F, F, F), "Takhar": ("North-eastern", F, F, F, 155, 274, 3401),
    "Balkh": ("Northern", 2177, 4542, 132, 181, F, 136), "Faryab": ("Northern", 4778, 6929, 532, 565, 304, 212),
    "Jawzjan": ("Northern", 708, 1359, F, 153, 146, 550), "Samangan": ("Northern", 141, 132, F, F, F, F),
    "Sar-e-Pul": ("Northern", 1975, 3454, 318, F, 116, 345),
    "Helmand": ("South-western", 109778, 122045, 142, 757, 681, 3525), "Kandahar": ("South-western", 16971, 29229, 3544, 884, 481, 1558),
    "Nimroz": ("South-western", 2304, 2429, 102, F, F, F), "Uruzgan": ("South-western", 9746, 14557, 647, 115, F, F),
    "Zabul": ("South-western", 980, 1531, 882, 118, 132, F),
    "Khost": ("Southern", F, F, F, F, F, F), "Ghazni": ("Southern", 127, 163, F, F, F, F),
    "Paktya": ("Southern", F, F, F, F, F, F), "Paktika": ("Southern", F, F, F, F, F, F),
    "Badghis": ("Western", 4904, 14110, 368, 1255, 573, 2538), "Farah": ("Western", 11461, 15829, 127, 196, F, 240),
    "Ghor": ("Western", 1451, 1784, 647, 228, 183, 241), "Herat": ("Western", 290, 1337, F, F, F, 109),
}
REGIONS = {"Central": (1223, 1236, 0, 0, 0, 355), "Eastern": (3639, 7165, 1329, 528, 252, 503),
           "North-eastern": (3750, 4920, 1573, 7563, 6913, 32935), "Northern": (9780, 16415, 983, 899, 566, 1247),
           "South-western": (139780, 169791, 5316, 1874, 1294, 5145), "Western": (18107, 33059, 1142, 1679, 756, 3127)}
NATIONAL = {2021: 177000, 2022: 233000, 2023: 10800, 2024: 12800, 2025: 10200, 2026: 43300}
TONS = {2022: 6200, 2023: 333, 2024: 433, 2025: 296, 2026: 1466}
INTERVAL_2026 = {"hectares": [31700, 61200], "tons": [805, 2439]}
PROVINCE_INTERVALS_2026 = {"Badakhshan": [18091, 46074], "Badghis": [879, 8086], "Daykundi": [157, 749], "Kunar": [98, 542],
                           "Takhar": [None, 6405]}  # the printed lower bound for Takhar is garbled, so it is left out
# The authorities' reply in annex 3 of the survey. The body of the survey prints about 22,000 hectares destroyed, unverified.
AUTHORITIES = {"cultivated_ha": 24000, "destroyed_ha": 23000}


def rings(geometry):
    polygons = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
    return [p[0] for p in polygons]


def area_centre(ring):
    """Area and centre of one ring, on a flat projection that is good enough for one country."""
    a = cx = cy = 0.0
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        c = x1 * y2 - x2 * y1
        a += c
        cx += (x1 + x2) * c
        cy += (y1 + y2) * c
    return abs(a / 2), cx / (3 * a), cy / (3 * a)


def simplify(points, tol):
    """Douglas and Peucker."""
    if len(points) < 3:
        return points
    (x1, y1), (x2, y2) = points[0], points[-1]
    dx, dy = x2 - x1, y2 - y1
    length = (dx * dx + dy * dy) ** 0.5
    far, index = -1.0, 0
    for i, (x, y) in enumerate(points[1:-1], 1):
        d = abs(dy * x - dx * y + x2 * y1 - y2 * x1) / length if length else ((x - x1) ** 2 + (y - y1) ** 2) ** 0.5
        if d > far:
            far, index = d, i
    if far <= tol:
        return [points[0], points[-1]]
    return simplify(points[:index + 1], tol)[:-1] + simplify(points[index:], tol)


def outlines(raw, tol=0.03):
    with zipfile.ZipFile(raw / "afg_admin_boundaries.geojson.zip") as z:
        features = json.loads(z.read("afg_admin1.geojson"))["features"]
    out = {}
    for f in features:
        parts = sorted(rings(f["geometry"]), key=lambda r: -area_centre(r)[0])
        _, cx, cy = area_centre(parts[0])
        shapes = []
        for ring in parts[:3]:
            if area_centre(ring)[0] < 0.01 and shapes:
                continue
            half = len(ring) // 2
            kept = simplify(ring[:half + 1], tol)[:-1] + simplify(ring[half:], tol)
            shapes.append([[round(x, 3), round(y, 3)] for x, y in kept])
        out[f["properties"]["adm1_name"]] = {"centre": [round(cx, 3), round(cy, 3)], "rings": shapes}
    k.need(len(out) == 34, "34 provinces in the boundary file")
    return out


def build(raw):
    shapes = outlines(raw)
    k.need(set(shapes) == set(TABLE), f"province names match the boundaries: {set(shapes) ^ set(TABLE)}")
    # Regional totals include the small areas in provinces printed as poppy-free, each under 100 hectares.
    for region, printed in REGIONS.items():
        for i, year in enumerate(YEARS):
            mine = [v[i + 1] for v in TABLE.values() if v[0] == region]
            rest = printed[i] - sum(x or 0 for x in mine)
            k.need(-2 <= rest <= 2 + 100 * sum(x is None for x in mine), f"{region} {year}: provinces against the region, {rest}")
    for i, year in enumerate(YEARS):  # the national figure also holds areas in regions printed as poppy-free
        got = sum(r[i] for r in REGIONS.values()) + (sum(v[i + 1] or 0 for v in TABLE.values() if v[0] == "Southern"))
        rest = NATIONAL[year] - got
        k.need(-100 <= rest <= 600, f"{year}: regions against the national total, {rest}")
    centres = []
    for i, year in enumerate(YEARS):
        weights = [(shapes[n]["centre"], v[i + 1] or 0) for n, v in TABLE.items()]
        total = sum(w for _, w in weights)
        centres.append({"year": year, "lon": round(sum(c[0] * w for c, w in weights) / total, 2),
                        "lat": round(sum(c[1] * w for c, w in weights) / total, 2)})
    share = lambda region, year: round(100 * REGIONS[region][YEARS.index(year)] / sum(r[YEARS.index(year)] for r in REGIONS.values()))
    lat_km, lon_km = 111.0, 111.0 * k.math.cos(k.math.radians(34))
    a, b = centres[YEARS.index(2022)], centres[YEARS.index(2026)]
    moved = ((b["lat"] - a["lat"]) * lat_km) ** 2 + ((b["lon"] - a["lon"]) * lon_km) ** 2
    return {"opium": {
        "note": "Hectares of opium poppy. A null is a province the survey calls poppy-free, under 100 hectares.",
        "years": YEARS,
        "national": [{"year": y, "hectares": NATIONAL[y], "tons": TONS.get(y)} for y in YEARS],
        "interval_2026": INTERVAL_2026, "province_intervals_2026": PROVINCE_INTERVALS_2026,
        "provinces": [{"province": n, "region": v[0], "hectares": list(v[1:])} for n, v in sorted(TABLE.items())],
        "regions": {r: list(v) for r, v in REGIONS.items()},
        "north_east_share_2026": share("North-eastern", 2026), "south_west_share_2022": share("South-western", 2022),
        "centre_by_year": centres, "centre_moved_km_2022_to_2026": round(moved ** 0.5),
        "change_2022_to_2023_percent": round(100 * (NATIONAL[2023] / NATIONAL[2022] - 1)),
        "change_2025_to_2026_percent": round(100 * (NATIONAL[2026] / NATIONAL[2025] - 1)),
        "authorities_2026": AUTHORITIES},
        "outlines": {"note": "OCHA province boundaries, simplified for small maps. The boundaries shown do not imply endorsement "
                             "by the United Nations.", "provinces": shapes}}


def main(raw, out):
    for name, obj in build(raw).items():
        k.write_json(out, name + ".json", obj)


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    main(here / "raw", here / "out")
