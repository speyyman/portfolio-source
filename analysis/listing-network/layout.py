"""Deterministic force layout for the small network around a review row.

Standard library only. The same nodes, edges and settings always give the
same coordinates: the seed and the iteration count are fixed, nodes are
visited in the order given, and every coordinate is rounded to 3 decimals
so the bytes written to a file are stable.

Nodes are opaque keys (list IDs, address keys, LEIs). No names are used.
Result: {key: (x, y)} with x and y in the 0 to 1 box.
"""
import math
import random

SEED = 20260715
ITERATIONS = 300
MIN_DIST = 0.045
MARGIN = 0.06


def _dedupe(nodes):
    seen, out = set(), []
    for k in nodes:
        if k not in seen:
            seen.add(k)
            out.append(k)
    return out


def _force(keys, edges, rng):
    n = len(keys)
    idx = {k: i for i, k in enumerate(keys)}
    # Start on a circle with a small seeded wobble, so runs never begin stacked.
    pos = []
    for i in range(n):
        a = 2 * math.pi * i / max(n, 1)
        pos.append([0.5 + 0.3 * math.cos(a) + rng.uniform(-0.02, 0.02),
                    0.5 + 0.3 * math.sin(a) + rng.uniform(-0.02, 0.02)])
    pairs = []
    for a, b in edges:
        if a in idx and b in idx and a != b:
            pairs.append((idx[a], idx[b]))
    if n < 2:
        return pos
    k = math.sqrt(1.0 / n)
    temp = 0.1
    for it in range(ITERATIONS):
        disp = [[0.0, 0.0] for _ in range(n)]
        for i in range(n):
            for j in range(i + 1, n):
                dx = pos[i][0] - pos[j][0]
                dy = pos[i][1] - pos[j][1]
                d = math.hypot(dx, dy)
                if d < 1e-6:
                    dx, dy, d = rng.uniform(-1e-3, 1e-3), rng.uniform(-1e-3, 1e-3), 1e-3
                f = k * k / d
                disp[i][0] += dx / d * f
                disp[i][1] += dy / d * f
                disp[j][0] -= dx / d * f
                disp[j][1] -= dy / d * f
        for i, j in pairs:
            dx = pos[i][0] - pos[j][0]
            dy = pos[i][1] - pos[j][1]
            d = max(math.hypot(dx, dy), 1e-6)
            f = d * d / k
            disp[i][0] -= dx / d * f
            disp[i][1] -= dy / d * f
            disp[j][0] += dx / d * f
            disp[j][1] += dy / d * f
        # Weak pull to the centre keeps separate components in the box.
        for i in range(n):
            disp[i][0] += (0.5 - pos[i][0]) * 0.5
            disp[i][1] += (0.5 - pos[i][1]) * 0.5
            m = math.hypot(disp[i][0], disp[i][1])
            if m > 0:
                s = min(m, temp) / m
                pos[i][0] += disp[i][0] * s
                pos[i][1] += disp[i][1] * s
        temp = 0.1 * (1 - (it + 1) / ITERATIONS) + 0.001
    return pos


def _fit(pos):
    xs = [p[0] for p in pos]
    ys = [p[1] for p in pos]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    span = max(x1 - x0, y1 - y0, 1e-9)
    lo, size = MARGIN, 1 - 2 * MARGIN
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for p in pos:
        p[0] = 0.5 + (p[0] - cx) / span * size
        p[1] = 0.5 + (p[1] - cy) / span * size
        p[0] = min(max(p[0], lo / 2), 1 - lo / 2)
        p[1] = min(max(p[1], lo / 2), 1 - lo / 2)


def _separate(pos, min_dist):
    n = len(pos)
    for _ in range(400):
        moved = False
        for i in range(n):
            for j in range(i + 1, n):
                dx = pos[j][0] - pos[i][0]
                dy = pos[j][1] - pos[i][1]
                d = math.hypot(dx, dy)
                if d >= min_dist:
                    continue
                moved = True
                if d < 1e-9:
                    dx, dy, d = 1.0, 0.0, 1.0
                push = (min_dist - d) / 2 + 1e-4
                ux, uy = dx / d, dy / d
                pos[i][0] -= ux * push
                pos[i][1] -= uy * push
                pos[j][0] += ux * push
                pos[j][1] += uy * push
        for p in pos:
            p[0] = min(max(p[0], 0.0), 1.0)
            p[1] = min(max(p[1], 0.0), 1.0)
        if not moved:
            break


def layout(nodes, edges, seed=SEED, min_dist=MIN_DIST):
    """Return {key: (x, y)} in the 0 to 1 box, rounded to 3 decimals.

    The minimum distance is lowered for crowded inputs so that it can be met
    inside the box. Rounding is allowed for by aiming slightly above it.
    """
    keys = _dedupe(nodes)
    if not keys:
        return {}
    rng = random.Random(seed)
    pos = _force(keys, list(edges), rng)
    if len(keys) == 1:
        return {keys[0]: (0.5, 0.5)}
    _fit(pos)
    eff = min(min_dist, 0.8 / math.sqrt(len(keys)))
    _separate(pos, eff * 1.03 + 0.0012)
    return {k: (round(p[0], 3), round(p[1], 3)) for k, p in zip(keys, pos)}


def min_distance(coords):
    pts = list(coords.values())
    best = float("inf")
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            best = min(best, math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]))
    return best
