"""Read raw/, write totals to out/*.json and out/plate-N.svg, copy the SVGs to the site. Run: python -I build.py

Only the type and programme columns are kept from each row. Names, titles, vessel fields and remarks are
dropped as each row is read and are never written anywhere.
"""
import csv
import json
import shutil
import textwrap
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from xml.sax.saxutils import escape
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # python -I leaves it off the path
import plate_theme  # noqa: E402

HERE = Path(__file__).resolve().parent
RAW, OUT = HERE / "raw", HERE / "out"
PUBLIC = HERE.parents[1] / "public" / "work" / "sanctions-list"
COLUMNS, TYPE, PROGRAM, TOP, UNIT, PER_ROW = 12, 2, 3, 15, 100, 20
TEXT, TEXT2, RULE_STRONG = "#ECEEEC", "#C0C5C4", "#4E5354"
TYPES = {"-0-": ("entity", "Entities", "#F5B52E"), "individual": ("individual", "Individuals", "#F07C90"),
         "vessel": ("vessel", "Vessels", "#7FB2E5"), "aircraft": ("aircraft", "Aircraft", "#C0C5C4")}


def read_rows():
    data = (RAW / "SDN.CSV").read_bytes()
    try:
        text, encoding = data.decode("utf-8"), "utf-8"
    except UnicodeDecodeError:
        text, encoding = data.decode("cp1252"), "cp1252"
    kept, skipped = [], 0
    for row in csv.reader(text.splitlines()):
        if len(row) == COLUMNS:
            kept.append((row[TYPE].strip(), row[PROGRAM].strip()))
        elif "".join(row).strip("\x1a \t"):
            raise SystemExit(f"a row has {len(row)} fields, expected {COLUMNS}: the layout may have changed")
        else:
            skipped += 1  # the end-of-file marker
    return kept, encoding, skipped


def tags_of(program):
    return [t.strip().strip("[]").strip() for t in program.split("] [")]


class Table(HTMLParser):
    """Rows of OFAC's program-tag table as lists of cell text."""

    def __init__(self):
        super().__init__()
        self.rows, self.cell = [], None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.rows.append([])
        elif tag == "td" and self.rows:
            self.cell = []

    def handle_endtag(self, tag):
        if tag == "td" and self.cell is not None:
            self.rows[-1].append(" ".join("".join(self.cell).split()))
            self.cell = None

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)


def program_names():
    table = Table()
    table.feed((RAW / "program-tags.html").read_text(encoding="utf-8"))
    return {r[0].strip("[]").upper(): r[3] for r in table.rows if len(r) == 4}


def write_json(name, obj):
    (OUT / name).write_text(json.dumps(obj, indent=1) + "\n", encoding="utf-8", newline="\n")


def svg(name, w, h, title, desc, body):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
         f'font-family="Host Grotesk, system-ui, sans-serif" font-size="13" fill="{TEXT2}">\n'
         f"<title>{escape(title)}</title>\n<desc>{escape(desc)}</desc>\n" + "\n".join(body) + "\n</svg>\n")
    (OUT / name).write_text(plate_theme.apply(s), encoding="utf-8", newline="\n")


def text(x, y, s, fill=TEXT2, anchor="start"):
    return f'<text x="{x:.1f}" y="{y:.1f}" fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>'


def rect(x, y, w, h, fill):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"/>'


def plate_types(types, total, narrow=False):
    """narrow: the same plate laid out 320 wide for phones, so its text is not scaled down."""
    w = 320 if narrow else 520
    body = [rect(0, 4, 10, 10, TEXT2), text(16, 13, f"= {UNIT} entries")]
    y = 46
    for t in types:
        body += [text(0, y, t["label"], TEXT), text(w, y, f"{t['entries']:,}", TEXT, "end")]
        y += 10
        units = t["entries"] / UNIT
        count = int(units) + (1 if t["entries"] % UNIT else 0)
        for i in range(count):  # a remainder is a square clipped from the right, never a smaller one
            share = min(1.0, units - i)
            body.append(rect((i % PER_ROW) * 13, y + (i // PER_ROW) * 13, 10 * share, 10, t["colour"]))
        y += ((count - 1) // PER_ROW + 1) * 13 + 32
    desc = f"{total:,} entries: " + ", ".join(f"{t['label'].lower()} {t['entries']:,}" for t in types) + "."
    svg("plate-1-narrow.svg" if narrow else "plate-1.svg", w, y - 24, "SDN list entries by type", desc, body)


def plate_programs(rows, narrow=False):
    w, x0, bar_max = (320, 0, 250) if narrow else (520, 0, 440)
    biggest = max(r["entries"] for r in rows)
    body, y = [], 0
    for r in rows:
        label = r["tag"] + (f"  ({r['program']})" if r["program"] else "")
        if narrow:  # the tag, then its programme name wrapped under it
            label = r["tag"]
            for part in textwrap.wrap(r["program"], 40):
                body.append(text(x0, y + 31, part))
                y += 17
            y_tag = y - 17 * len(textwrap.wrap(r["program"], 40))
            y += 5  # air between the name and the bar's count
        else:
            y_tag = y
        bw = r["entries"] / biggest * bar_max
        body += [text(x0, y_tag + 13, label, TEXT), rect(x0, y + 19, bw, 9, "#7F8789" if r["tag"] == "All other tags" else "#F5B52E"),
                 text(x0 + bw + 8, y + 28, f"{r['entries']:,}", TEXT)]
        y += 44 if narrow else 36
    desc = " ".join(f"{r['tag']}: {r['entries']:,}." for r in rows)
    svg("plate-2-narrow.svg" if narrow else "plate-2.svg", w, y, f"SDN list entries per programme tag, {TOP} largest", desc, body)


def main():
    rows, encoding, skipped = read_rows()
    total = len(rows)
    by_type = Counter(t for t, _ in rows)
    if set(by_type) - set(TYPES):
        raise SystemExit(f"unknown SDN_Type values: {set(by_type) - set(TYPES)}")
    types = sorted(({"type": TYPES[k][0], "label": TYPES[k][1], "colour": TYPES[k][2], "entries": n,
                     "percent": round(100 * n / total, 1)} for k, n in by_type.items()), key=lambda t: -t["entries"])
    per_entry = [set(tags_of(p)) for _, p in rows]
    by_tag = Counter(t for tags in per_entry for t in tags)
    names = program_names()
    ranked = sorted(by_tag.items(), key=lambda kv: (-kv[1], kv[0]))
    listed = [{"tag": t, "program": names.get(t.upper(), ""), "entries": n} for t, n in ranked]
    rest = listed[TOP:]
    top = listed[:TOP] + [{"tag": "All other tags", "program": "", "entries": sum(r["entries"] for r in rest)}]
    groups = Counter()  # entries counted once per programme name, however many of its tags they carry
    for tags in per_entry:
        groups.update({n for t in tags if t.upper() in names for n in names[t.upper()].split(", ")})
    accessed = next(p["accessed_utc"] for p in json.loads((OUT / "provenance.json").read_text(encoding="utf-8"))
                    if p["file"] == "SDN.CSV")
    summary = {
        "accessed_utc": accessed, "encoding": encoding, "trailing_rows_skipped": skipped, "columns": COLUMNS,
        "total_entries": total, "distinct_tags": len(by_tag), "tags_listed": TOP, "other_tags": len(rest),
        "tag_memberships": sum(by_tag.values()), "memberships_minus_entries": sum(by_tag.values()) - total,
        "entries_with_more_than_one_tag": sum(len(t) > 1 for t in per_entry),
        "tags_without_a_definition": sorted(t for t in by_tag if t.upper() not in names),
        "largest_programme_names": [{"program": p, "entries": n, "percent": round(100 * n / total, 1)}
                                    for p, n in sorted(groups.items(), key=lambda kv: (-kv[1], kv[0]))[:5]],
        "unit_entries": UNIT,
    }
    write_json("summary.json", summary)
    write_json("types.json", [{k: v for k, v in t.items() if k != "colour"} for t in types])
    write_json("programs.json", {"top": top, "all": listed})
    for narrow in (False, True):
        plate_types(types, total, narrow)
        plate_programs(top, narrow)
    PUBLIC.mkdir(parents=True, exist_ok=True)
    for f in OUT.glob("plate-*.svg"):
        shutil.copy(f, PUBLIC / f.name)
    shutil.copy(OUT / "programs.json", PUBLIC / "programs.json")
    print(json.dumps(summary, indent=1))
    for t in types:
        print(t["label"], t["entries"], t["percent"])
    for r in top:
        print(r["tag"], "|", r["program"], "|", r["entries"])


if __name__ == "__main__":
    main()
