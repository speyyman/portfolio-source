"""Read raw/, write out/*.json and out/plate-N.svg, copy the SVGs to the site. Run: python -I build.py"""
import csv
import json
import shutil
from pathlib import Path
from xml.sax.saxutils import escape
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # python -I leaves it off the path
import plate_theme  # noqa: E402

HERE = Path(__file__).resolve().parent
RAW, OUT = HERE / "raw", HERE / "out"
PUBLIC = HERE.parents[1] / "public" / "work" / "civil-liberties"
FIRST, LAST, THRESHOLD, TOP = 2015, 2025, 0.10, 12
# THRESHOLD is no longer how countries are classed. It is kept to show what a round-number cut would say.
TEXT, TEXT2, RULE, RULE_STRONG, BAND = "#ECEEEC", "#C0C5C4", "#2F3334", "#4E5354", "#232627"
CLASSES = [("fell", "Clearly fell", "#F07C90"), ("unclear", "Ranges overlap", "#7F8789"), ("rose", "Clearly rose", "#7FB2E5")]


def load():
    """A change counts when the two years' 68% ranges do not overlap, which is the test V-Dem suggests."""
    values = {}
    with open(OUT / "vdem-civlib.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            values.setdefault((r["country_text_id"], r["country_name"]), {})[int(r["year"])] = (
                float(r["v2x_civlib"]), float(r["v2x_civlib_codelow"]), float(r["v2x_civlib_codehigh"]))
    out = []
    for (code, name), v in values.items():
        if FIRST in v and LAST in v:
            (a, a_low, a_high), (z, z_low, z_high) = v[FIRST], v[LAST]
            cls = "fell" if z_high < a_low else "rose" if z_low > a_high else "unclear"
            out.append({"code": code, "country": name, "start": a, "start_low": a_low, "start_high": a_high,
                        "end": z, "end_low": z_low, "end_high": z_high, "change": round(z - a, 3), "class": cls})
    return sorted(out, key=lambda r: (r["change"], r["country"]))


def write_json(name, obj):
    (OUT / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def svg(name, w, h, title, desc, body):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
         f'font-family="Host Grotesk, system-ui, sans-serif" font-size="13" fill="{TEXT2}">\n'
         f"<title>{escape(title)}</title>\n<desc>{escape(desc)}</desc>\n" + "\n".join(body) + "\n</svg>\n")
    (OUT / name).write_text(plate_theme.apply(s), encoding="utf-8", newline="\n")


def text(x, y, s, fill=TEXT2, anchor="start"):
    return f'<text x="{x:.1f}" y="{y:.1f}" fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>'


def line(x1, y1, x2, y2, stroke, width=1):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{width}"/>'


def plate_units(rows, counts, narrow=False):
    """narrow: the same plate laid out 320 wide for phones, so its text is not scaled down."""
    w, per_row, pitch = 320 if narrow else 520, 20, 13
    body = [f'<rect x="0" y="4" width="10" height="10" fill="{TEXT2}"/>', text(16, 13, "= 1 country or territory")]
    y = 46
    for key, label, colour in CLASSES:
        body += [text(0, y, label, TEXT), text(w, y, str(counts[key]), TEXT, "end")]
        y += 10
        for i in range(counts[key]):
            body.append(f'<rect x="{(i % per_row) * pitch}" y="{y + (i // per_row) * pitch}" width="10" height="10" fill="{colour}"/>')
        y += ((counts[key] - 1) // per_row + 1) * pitch + 32
    desc = (f"Of {len(rows)} countries and territories, {counts['fell']} clearly fell, {counts['rose']} clearly rose "
            f"and {counts['unclear']} have overlapping ranges, {FIRST} to {LAST}.")
    svg("plate-1-narrow.svg" if narrow else "plate-1.svg", w, y - 24, f"Countries by change in civil liberties, {FIRST} to {LAST}", desc, body)


def plate_ranges(top, narrow=False):
    w = 320 if narrow else 520
    left, right, row, first = 8, w - 12, 40, 44
    sx = lambda v: left + v * (right - left)
    end = first + row * len(top)
    body = [f'<circle cx="6" cy="10" r="4" fill="#1A1A19" stroke="#F07C90" stroke-width="1.5"/>', text(16, 15, str(FIRST), TEXT),
            '<circle cx="76" cy="10" r="4" fill="#F07C90"/>', text(86, 15, str(LAST), TEXT),
            text(w, 15, "line = range", anchor="end")]
    for v in (0, 0.25, 0.5, 0.75, 1):
        body.append(line(sx(v), first - 12, sx(v), end, RULE))
        body.append(text(sx(v), end + 18, f"{v:g}", anchor="start" if v == 0 else "end" if v == 1 else "middle"))
    for i, r in enumerate(top):
        y = first + i * row
        cy = y + 16
        body += [f'<rect x="0" y="{y - 11:.1f}" width="{w}" height="17" fill="#1A1A19"/>', text(0, y + 2, r["country"], TEXT),
                 text(w, y + 2, f"{r['start']:.2f} → {r['end']:.2f}", TEXT, "end"),
                 line(sx(r["start_low"]), cy, sx(r["start_high"]), cy, "#C0C5C4", 2),
                 line(sx(r["end_low"]), cy, sx(r["end_high"]), cy, "#F07C90", 4),
                 f'<circle cx="{sx(r["start"]):.1f}" cy="{cy:.1f}" r="4" fill="#1A1A19" stroke="#F07C90" stroke-width="1.5"/>',
                 f'<circle cx="{sx(r["end"]):.1f}" cy="{cy:.1f}" r="3" fill="#F07C90"/>']
    desc = " ".join(f"{r['country']}: {r['start']} ({r['start_low']} to {r['start_high']}) in {FIRST}, "
                    f"{r['end']} ({r['end_low']} to {r['end_high']}) in {LAST}." for r in top)
    svg("plate-2-narrow.svg" if narrow else "plate-2.svg", w, end + 24, f"The {len(top)} largest clear falls, {FIRST} to {LAST}", desc, body)


def plate_strip(rows, counts, narrow=False):
    w, left, right, lo, hi, dot, pitch = (320, 14, 306, -0.6, 0.6, 2.6, 6) if narrow else (520, 14, 506, -0.6, 0.6, 2.6, 6)
    sx = lambda v: left + (v - lo) / (hi - lo) * (right - left)
    bins = {}
    for r in rows:
        bins.setdefault(int((sx(r["change"]) - left) // pitch), []).append(r)
    tall = max(len(b) for b in bins.values())
    base = 40 + tall * pitch
    body = [line(sx(0), 24, sx(0), base, RULE_STRONG), text(sx(0), 16, "no change", TEXT2, "middle"),
            text(left, 16, f"fell: {counts['fell']}", TEXT), text(right, 16, f"rose: {counts['rose']}", TEXT, "end")]
    for k, group in sorted(bins.items()):
        for i, r in enumerate(group):
            colour = dict((c[0], c[2]) for c in CLASSES)[r["class"]]
            body.append(f'<circle cx="{left + k * pitch + pitch / 2:.1f}" cy="{base - 4 - i * pitch:.1f}" r="{dot}" fill="{colour}"/>')
    body.append(line(left, base, right, base, RULE_STRONG))
    for v in (-0.6, -0.4, -0.2, 0, 0.2, 0.4, 0.6):
        body += [line(sx(v), base, sx(v), base + 5, RULE_STRONG), text(left - 10 if v == lo else right + 10 if v == hi else sx(v), base + 20, f"{v:+g}" if v else "0",
                                                             anchor="start" if v == lo else "end" if v == hi else "middle")]
    body.append(text(right, base + 40, f"change in index, {FIRST} to {LAST}", anchor="end"))
    desc = (f"One dot per country or territory, {len(rows)} in all. {counts['fell']} clearly fell, "
            f"{counts['unclear']} have overlapping ranges, {counts['rose']} clearly rose. "
            f"Changes run from {rows[0]['change']} to {rows[-1]['change']}.")
    svg("plate-3-narrow.svg" if narrow else "plate-3.svg", w, base + 48, f"Distribution of change, {FIRST} to {LAST}", desc, body)


def main():
    rows = load()
    counts = {k: sum(r["class"] == k for r in rows) for k, _, _ in CLASSES}
    top = [r for r in rows if r["class"] == "fell"][:TOP]
    median = sorted(r["change"] for r in rows)
    n = len(median)
    summary = {
        "first_year": FIRST, "last_year": LAST, "range_percent": 68, "index_min": 0, "index_max": 1,
        "countries": n, **counts,
        "lower_at_all": sum(r["change"] < 0 for r in rows), "higher_at_all": sum(r["change"] > 0 for r in rows),
        "unchanged": sum(r["change"] == 0 for r in rows),
        "median_change": round((median[(n - 1) // 2] + median[n // 2]) / 2, 4),
        "largest_fall": rows[0], "largest_rise": rows[-1], "top_fallers_listed": len(top),
        # What a plain cut at 0.10, with no ranges, would have said.
        "cut": {"threshold": THRESHOLD, "fell": sum(r["change"] <= -THRESHOLD for r in rows),
                "rose": sum(r["change"] >= THRESHOLD for r in rows)},
    }
    write_json("changes.json", rows)
    write_json("summary.json", summary)
    plate_ranges(top)
    plate_ranges(top, narrow=True)
    for narrow in (False, True):
        plate_units(rows, counts, narrow)
        plate_strip(rows, counts, narrow)
    PUBLIC.mkdir(parents=True, exist_ok=True)
    for f in OUT.glob("plate-*.svg"):
        shutil.copy(f, PUBLIC / f.name)
    shutil.copy(OUT / "changes.json", PUBLIC / "changes.json")
    print(json.dumps(summary, indent=1))
    for r in top:
        print(r["country"], r["start"], r["end"], r["change"])


if __name__ == "__main__":
    main()
