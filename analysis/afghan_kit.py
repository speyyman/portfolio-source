"""Shared readers, small statistics and checks for the Afghanistan analyses. Standard library only."""
import csv
import io
import json
import math
import zipfile
from pathlib import Path
from statistics import mean, median

csv.field_size_limit(10_000_000)


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(out, name, obj):
    out.mkdir(exist_ok=True)
    (out / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def number(text):
    """'1,234 ' -> 1234.0. Empty and dash cells are zero."""
    t = str(text).replace(",", "").strip()
    return float(t) if t and t != "-" else 0.0


def need(ok, label):
    if not ok:
        raise AssertionError(label)


def close(a, b, tol, label):
    need(abs(a - b) <= tol, f"{label}: {a} is not within {tol} of {b}")


def months(first, last):
    """'2018-01' to '2018-03' -> the three month keys."""
    y, m = int(first[:4]), int(first[5:7])
    out = []
    while f"{y}-{m:02d}" <= last:
        out.append(f"{y}-{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


# ---- UCDP

def ged_final(raw):
    with zipfile.ZipFile(raw / "ged261-csv.zip") as z, z.open(z.namelist()[0]) as f:
        return [r for r in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig", newline="")) if r["country"] == "Afghanistan"]


def ged_candidates(raw, names):
    """Candidate rows for Afghanistan. A later file replaces an event it repeats."""
    rows = {}
    for name in names:
        for r in read_csv(raw / name):
            if r["country"] == "Afghanistan":
                rows[r["id"]] = r
    return list(rows.values())


# ---- least squares and counts

def solve(a, b):
    """Solve a x = b for a small square matrix. b may be a matrix (list of rows)."""
    n = len(a)
    m = [list(a[i]) + list(b[i]) for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(m[r][c]))
        m[c], m[p] = m[p], m[c]
        need(abs(m[c][c]) > 1e-12, "singular matrix")
        for r in range(n):
            if r != c and m[r][c]:
                f = m[r][c] / m[c][c]
                m[r] = [x - f * y for x, y in zip(m[r], m[c])]
    return [[m[i][j] / m[i][i] for j in range(n, len(m[i]))] for i in range(n)]


def ols(x, y):
    k = len(x[0])
    xx = [[sum(r[i] * r[j] for r in x) for j in range(k)] for i in range(k)]
    xy = [[sum(r[i] * v for r, v in zip(x, y))] for i in range(k)]
    return [row[0] for row in solve(xx, xy)]


def poisson(x, y, start=None, rounds=60):
    """Poisson regression with a log link by iterated least squares. Returns (coefficients, fitted, deviance)."""
    beta = start or ols(x, [math.log(v + 0.5) for v in y])
    for _ in range(rounds):
        mu = [math.exp(min(30, max(-30, sum(b * v for b, v in zip(beta, r))))) for r in x]
        z = [math.log(m) + (v - m) / m for m, v in zip(mu, y)]
        w = [math.sqrt(m) for m in mu]
        new = ols([[w_i * v for v in r] for w_i, r in zip(w, x)], [w_i * v for w_i, v in zip(w, z)])
        done = max(abs(a - b) for a, b in zip(new, beta)) < 1e-9
        beta = new
        if done:
            break
    mu = [math.exp(sum(b * v for b, v in zip(beta, r))) for r in x]
    dev = 2 * sum((v * math.log(v / m) if v else 0) - (v - m) for v, m in zip(y, mu))
    return beta, mu, dev


def hac_errors(x, y, mu, lags=6):
    """Newey-West standard errors for the Poisson fit, so that linked months do not look like new evidence."""
    k, n = len(x[0]), len(x)
    bread = [[sum(m * r[i] * r[j] for r, m in zip(x, mu)) for j in range(k)] for i in range(k)]
    score = [[(v - m) * a for a in r] for r, v, m in zip(x, y, mu)]
    meat = [[0.0] * k for _ in range(k)]
    for lag in range(lags + 1):
        weight = 1 - lag / (lags + 1)
        for t in range(lag, n):
            for i in range(k):
                for j in range(k):
                    g = score[t][i] * score[t - lag][j]
                    meat[i][j] += weight * g
                    if lag:
                        meat[j][i] += weight * g
    inv = solve(bread, [[float(i == j) for j in range(k)] for i in range(k)])
    cov = [[sum(inv[i][a] * meat[a][b] * inv[b][j] for a in range(k) for b in range(k)) for j in range(k)] for i in range(k)]
    return [math.sqrt(max(cov[i][i], 0)) for i in range(k)]


__all__ = ["csv", "math", "mean", "median"]
