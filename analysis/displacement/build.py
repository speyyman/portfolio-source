"""Read raw/ UNHCR responses, write out/*.json and out/plate-N.svg, copy the SVGs to the site. Run: python -I build.py"""
import json
import shutil
from pathlib import Path
from xml.sax.saxutils import escape
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # python -I leaves it off the path
import plate_theme  # noqa: E402

HERE = Path(__file__).resolve().parent
RAW, OUT = HERE / "raw", HERE / "out"
PUBLIC = HERE.parents[1] / "public" / "work" / "displacement"

UNIT = 50_000  # people per figure in plate 2
TOP = 8
# (field, label, colour)
PARTS = [("idps", "Internally displaced", "#F5B52E"), ("refugees", "Refugees", "#7FB2E5"),
         ("asylum_seekers", "Asylum-seekers", "#F07C90"), ("oip", "Others in need of protection", "#C0C5C4")]
TEXT, TEXT2, RULE = "#ECEEEC", "#C0C5C4", "#2F3334"
NAMES = {"United Kingdom of Great Britain and Northern Ireland": "United Kingdom"}


def value(v):
    """'-' means not reported: keep it as None, never zero."""
    return None if v in ("-", None, "") else int(v)


def total_of(row, keys):
    return sum(row[k] for k in keys if row[k] is not None)


def load(name):
    return json.loads((RAW / name).read_text(encoding="utf-8"))["items"]


def yearly_rows():
    rows = []
    for item in sorted(load("totals.json"), key=lambda i: i["year"]):
        row = {"year": item["year"], **{k: value(item[k]) for k, _, _ in PARTS}}
        row["total"] = total_of(row, [k for k, _, _ in PARTS])
        row["returned_refugees"] = value(item["returned_refugees"])
        row["returned_idps"] = value(item["returned_idps"])
        prev = rows[-1] if rows else None
        row["change"] = None if not prev else {
            k: (None if row[k] is None or prev[k] is None else row[k] - prev[k])
            for k in [p[0] for p in PARTS] + ["total"]}
        rows.append(row)
    return rows


def host_rows():
    rows = []
    for path in sorted(RAW.glob("hosts-*.json")):
        for item in load(path.name):
            row = {"coa_iso": item["coa_iso"], "country": NAMES.get(item["coa_name"], item["coa_name"]),
                   "refugees": value(item["refugees"]), "asylum_seekers": value(item["asylum_seekers"])}
            row["total"] = total_of(row, ["refugees", "asylum_seekers"])
            if row["total"]:
                rows.append(row)
    return sorted(rows, key=lambda r: (-r["total"], r["country"]))


def write_json(name, obj):
    (OUT / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def svg(name, w, h, title, desc, body):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
         f'font-family="Host Grotesk, system-ui, sans-serif" font-size="13" fill="{TEXT2}">\n'
         f"<title>{escape(title)}</title>\n<desc>{escape(desc)}</desc>\n" + "\n".join(body) + "\n</svg>\n")
    (OUT / name).write_text(plate_theme.apply(s), encoding="utf-8", newline="\n")


def text(x, y, s, fill=TEXT2, anchor="start", size=13):
    return f'<text x="{x:.1f}" y="{y:.1f}" fill="{fill}" text-anchor="{anchor}" font-size="{size}">{escape(s)}</text>'


def rect(x, y, w, h, fill):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"/>'


def plate_years(rows, narrow=False):
    """narrow: the same plate laid out 320 wide for phones, so its text is not scaled down."""
    w, h, left, top, bottom = (320, 400, 28, 132, 42) if narrow else (520, 380, 40, 112, 42)
    pad = 2 if narrow else 5  # space each side of a bar
    base = h - bottom
    parts = [p for p in PARTS if any(r[p[0]] for r in rows)]
    step = 2_000_000
    top_value = (max(r["total"] for r in rows) // step + 1) * step
    sy = (base - top) / top_value
    slot = (w - left) / len(rows)
    last = rows[-1]
    body = []
    for i, (k, label, colour) in enumerate(parts):  # legend with the latest values
        y = (36 if narrow else 16) + i * 20
        body += [rect(0, y - 10, 10, 10, colour), text(16, y, label, TEXT),
                 text(w, y, f"{last[k]:,}" + ("" if narrow else f" at end-{last['year']}"), TEXT, "end")]
    if narrow:
        body.append(text(w, 16, f"at end-{last['year']}", anchor="end"))
    body.append(text(0, top - 18, "millions of people"))
    for v in range(0, top_value + 1, step):
        y = base - v * sy
        body += [f'<line x1="{left}" y1="{y:.1f}" x2="{w}" y2="{y:.1f}" stroke="{RULE}"/>',
                 text(left - 8, y + 4, str(v // 1_000_000), anchor="end")]
    for i, r in enumerate(rows):
        x, y = left + i * slot + pad, base
        for k, _, colour in parts:
            if r[k]:
                y -= r[k] * sy
                body.append(rect(x, y, slot - 2 * pad, r[k] * sy, colour))
        cx = left + i * slot + slot / 2
        body.append(text(cx, base + 18, f"{r['year'] % 100:02d}", anchor="middle"))
    body.append(text(w, base + 36, "end of year, 2015 to 2025", anchor="end"))
    desc = "; ".join(f"end-{r['year']}: " + ", ".join(f"{label} {r[k]:,}" for k, label, _ in parts) + f", total {r['total']:,}"
                     for r in rows) + "."
    svg("plate-1-narrow.svg" if narrow else "plate-1.svg", w, h, "People from Sudan displaced, end of each year", desc, body)


def person(x, y, share, colour, i):
    """One pictogram, 10x14. A remainder is the same figure clipped from the right, never a smaller one."""
    fig = (f'<circle cx="{x + 5:.1f}" cy="{y + 3:.1f}" r="3" fill="{colour}"/>'
           f'<rect x="{x + 1:.1f}" y="{y + 7:.1f}" width="8" height="7" fill="{colour}"/>')
    if share >= 1:
        return fig
    return (f'<clipPath id="part{i}"><rect x="{x:.1f}" y="{y:.1f}" width="{10 * share:.2f}" height="14"/></clipPath>'
            f'<g clip-path="url(#part{i})">{fig}</g>')


def plate_hosts(rows, year, narrow=False):
    w, per_row, colour = (320, 20, "#F5B52E") if narrow else (520, 30, "#F5B52E")
    body = [person(0, 3, 1, colour, 0), text(18, 16, f"= {UNIT:,} refugees and asylum-seekers")]
    y = 48
    for i, r in enumerate(rows, 1):
        body += [text(0, y, r["country"], TEXT), text(w, y, f"{r['total']:,}", TEXT, "end")]
        y += 10
        units = r["total"] / UNIT
        count = int(units) + (1 if r["total"] % UNIT else 0)
        for j in range(count):
            body.append(person((j % per_row) * 13, y + (j // per_row) * 17, min(1.0, units - j), colour, i))
        y += ((count - 1) // per_row + 1) * 17 + 24
    desc = " ".join(f"{r['country']}: {r['total']:,}." for r in rows)
    svg("plate-2-narrow.svg" if narrow else "plate-2.svg", w, y - 16, f"Where refugees and asylum-seekers from Sudan lived, end-{year}", desc, body)


def main():
    years = yearly_rows()
    all_hosts = host_rows()
    last = years[-1]
    top, rest = all_hosts[:TOP], all_hosts[TOP:]
    other = {"coa_iso": None, "country": "All other",
             **{k: total_of({i: r[k] for i, r in enumerate(rest)}, range(len(rest))) for k in ("refugees", "asylum_seekers", "total")}}
    table = top + [other]
    hosts = {"year": last["year"], "rows": table, "other_countries": len(rest), "host_countries": len(all_hosts),
             "sum_of_rows": sum(r["total"] for r in table),
             "origin_total": last["refugees"] + last["asylum_seekers"]}
    summary = {
        "latest_end_year": last["year"], "first_year": years[0]["year"],
        "latest_total": last["total"], "first_total": years[0]["total"],
        "largest_host_percent": round(100 * top[0]["total"] / hosts["origin_total"], 1),
        "top_three_hosts": sum(r["total"] for r in top[:3]),
        "top_three_percent": round(100 * sum(r["total"] for r in top[:3]) / hosts["origin_total"], 1),
        "oip_reported_years": [y["year"] for y in years if y["oip"] is not None],
        "definitions": {"people_per_figure": UNIT, "hosts_listed": TOP},
    }
    OUT.mkdir(exist_ok=True)
    write_json("yearly.json", years)
    write_json("hosts.json", hosts)
    write_json("summary.json", summary)
    for narrow in (False, True):
        plate_years(years, narrow)
        plate_hosts(table, last["year"], narrow)
    PUBLIC.mkdir(parents=True, exist_ok=True)
    for f in OUT.glob("plate-*.svg"):
        shutil.copy(f, PUBLIC / f.name)
    print(json.dumps({"summary": summary, "hosts": hosts}, indent=1))
    for y in years:
        print(y)


if __name__ == "__main__":
    main()
