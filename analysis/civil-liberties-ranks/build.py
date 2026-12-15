"""A rank for each country as a range, not a number, for 2025. Run: python -I build.py
Reads the values that ../civil-liberties already extracted from V-Dem."""
import csv
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import plate_kit as k  # noqa: E402

YEAR = "2025"
SOURCE = HERE.parent / "civil-liberties" / "out" / "vdem-civlib.csv"


def ranks():
    """Best rank counts only countries clearly above; worst rank counts all but those clearly below."""
    with open(SOURCE, encoding="utf-8", newline="") as f:
        rows = [(r["country_name"], float(r["v2x_civlib"]), float(r["v2x_civlib_codelow"]), float(r["v2x_civlib_codehigh"]))
                for r in csv.DictReader(f) if r["year"] == YEAR]
    n = len(rows)
    out = []
    for name, value, low, high in sorted(rows, key=lambda r: (-r[1], r[0])):
        best = 1 + sum(o[2] > high for o in rows)
        worst = n - sum(o[3] < low for o in rows)
        out.append({"country": name, "value": value, "rank": len(out) + 1, "best": best, "worst": worst, "width": worst - best + 1})
    return out


def summary(data):
    return {"year": int(YEAR), "countries": len(data), "median_width": statistics.median(r["width"] for r in data),
            "narrow_ten": sum(r["width"] <= 10 for r in data), "wide_fifty": sum(r["width"] > 50 for r in data),
            "shown": [r for r in data[::9]]}


def plate(s, narrow=False):
    """narrow: 320 wide for phones. The wide plate is 600 wide with larger labels, so it reads at full width."""
    w, left, right, size, row = (320, 122, 310, 12, 19) if narrow else (600, 170, 584, 13, 22)
    n = s["countries"]
    sx = lambda v: left + (v - 1) * (right - left) / (n - 1)
    body = [k.text(0, 14, "Possible rank, 1 to " + str(n), size=13)]
    y = 32
    for r in s["shown"]:
        body += [k.text(0, y + 4, r["country"].replace("Sao Tome and Principe", "Sao Tome")[:16], k.TEXT, size=size), k.line(left, y, right, y, k.RULE),
                 k.line(sx(r["best"]), y, max(sx(r["worst"]), sx(r["best"]) + 2), y, k.RECORD, 6), k.dot(sx(r["rank"]), y, 3, k.TEXT)]
        y += row
    body += [k.text(left, y + 8, "1", size=12), k.text(right, y + 8, n, anchor="end", size=12)]
    k.svg(HERE, "ranks-narrow.svg" if narrow else "ranks.svg", w, y + 14, "How precisely a country can be ranked on civil liberties",
          " ".join(f"{r['country']}: between {r['best']} and {r['worst']}." for r in s["shown"]), body, "civil-liberties")


def main():
    data = ranks()
    s = summary(data)
    k.write_json(HERE, "ranks.json", data)
    k.write_json(HERE, "summary.json", s)
    plate(s)
    plate(s, narrow=True)


if __name__ == "__main__":
    main()
