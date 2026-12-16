"""Draw the contour map of Kabul behind the About page into public/topo.svg.

Run: python -I scripts/topo.py
Needs: rasterio, contourpy, numpy, scipy

Heights: Copernicus DEM GLO-30, read from the public AWS bucket.
Rivers: OpenStreetMap through the Overpass API.
"""
import json
import math
import urllib.parse
import urllib.request
from pathlib import Path

import contourpy
import numpy as np
import rasterio
from rasterio.merge import merge
from scipy.ndimage import gaussian_filter

LAT, LON = 34.5260, 69.1780          # central Kabul
WIDTH_KM, HEIGHT_KM = 40.0, 50.0
STEP_M = 40.0                        # grid spacing used for contouring
EVERY, INDEX = 50, 250               # contour interval and index contour, metres
W, H = 1600, 2000


dlat = HEIGHT_KM / 111.0
dlon = WIDTH_KM / (111.32 * math.cos(math.radians(LAT)))
west, east, south, north = LON - dlon / 2, LON + dlon / 2, LAT - dlat / 2, LAT + dlat / 2

tiles = []
for lat in range(math.floor(south), math.floor(north) + 1):
    for lon in range(math.floor(west), math.floor(east) + 1):
        name = f"Copernicus_DSM_COG_10_N{lat:02d}_00_E{lon:03d}_00_DEM"
        tiles.append(rasterio.open(f"https://copernicus-dem-30m.s3.amazonaws.com/{name}/{name}.tif"))
res = (dlon / (WIDTH_KM * 1000 / STEP_M), dlat / (HEIGHT_KM * 1000 / STEP_M))
# read a few cells beyond the frame, so no empty edge is left after the two tiles are joined
pad = 4
dem, _ = merge(tiles, bounds=(west - pad * res[0], south - pad * res[1], east + pad * res[0], north + pad * res[1]),
               res=res, resampling=rasterio.enums.Resampling.average)
z = gaussian_filter(dem[0].astype(float), 1.4)[pad:-pad, pad:-pad]   # takes buildings and sensor noise out of the lines
assert z.min() > 1000, "empty cells in the height grid"
ny, nx = z.shape


def simplify(p, tol):
    """Douglas-Peucker."""
    keep = np.zeros(len(p), bool)
    keep[[0, -1]] = True
    stack = [(0, len(p) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        d, v = p[a + 1:b] - p[a], p[b] - p[a]
        n = math.hypot(*v)
        dist = np.abs(v[0] * d[:, 1] - v[1] * d[:, 0]) / n if n else np.hypot(d[:, 0], d[:, 1])
        i = int(dist.argmax())
        if dist[i] > tol:
            m = a + 1 + i
            keep[m] = True
            stack += [(a, m), (m, b)]
    return p[keep]


def path(lines, tol=0.9):
    out = []
    for line in lines:
        q = np.rint(simplify(line, tol)).astype(int)
        if len(q) > 1:
            steps = np.diff(q, axis=0)
            out.append(f"M{q[0, 0]} {q[0, 1]}l" + " ".join(f"{x} {y}" for x, y in steps))
    return "".join(out).replace(" -", "-")


gen = contourpy.contour_generator(np.linspace(0, W, nx), np.linspace(0, H, ny), z)
thin, thick = [], []
for level in range(int(z.min() // EVERY + 1) * EVERY, int(z.max()) + 1, EVERY):
    for line in gen.lines(level):
        if np.abs(np.diff(line, axis=0)).sum() > 25:   # drop specks
            (thick if level % INDEX == 0 else thin).append(line)

# the river lines are saved beside this script; delete the file to fetch them again
saved = Path(__file__).with_name("kabul-rivers.json")
if saved.exists():
    ways = json.loads(saved.read_text(encoding="utf-8"))
else:
    query = f'[out:json][timeout:90];way["waterway"="river"]({south},{west},{north},{east});out geom;'
    for server in ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter",
                   "https://overpass.private.coffee/api/interpreter"):
        request = urllib.request.Request(server, data=urllib.parse.urlencode({"data": query}).encode(),
                                         headers={"User-Agent": "topo-script/1.0"})
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                ways = json.load(response)["elements"]
            break
        except (OSError, ValueError) as error:
            print(server, error)
    else:
        raise SystemExit("no Overpass server answered")
    saved.write_text(json.dumps([{"geometry": w["geometry"]} for w in ways]) + "\n", encoding="utf-8", newline="\n")
rivers = [np.array([((g["lon"] - west) / dlon * W, (north - g["lat"]) / dlat * H) for g in way["geometry"]]) for way in ways]

style = 'fill="none" stroke="#000" stroke-linecap="round" stroke-linejoin="round"'
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice">'
       f'<path d="{path(thin)}" {style} stroke-width="1"/>'
       f'<path d="{path(thick)}" {style} stroke-width="2.2"/>'
       f'<path d="{path(rivers, 0.6)}" {style} stroke-width="4.5"/></svg>\n')
Path(__file__).resolve().parents[1].joinpath("public", "topo.svg").write_text(svg, encoding="utf-8", newline="\n")
print(f"heights {z.min():.0f} to {z.max():.0f} m, {len(thin) + len(thick)} contour lines, {len(rivers)} river ways, {len(svg) // 1024} KB")
