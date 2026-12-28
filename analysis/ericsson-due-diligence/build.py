"""Read raw/, write out/*.json and out/plate-N.svg, copy the SVGs to the site. Run: python -I build.py"""
import datetime as dt
import html
import json
import re
import shutil
from pathlib import Path
from xml.sax.saxutils import escape
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # python -I leaves it off the path
import plate_theme  # noqa: E402

HERE = Path(__file__).resolve().parent
RAW, OUT = HERE / "raw", HERE / "out"
PUBLIC = HERE.parents[1] / "public" / "work" / "ericsson-due-diligence"

FIRST_YEAR = 2015
TAGS = {"net_sales": "Revenue", "net_income": "ProfitLoss", "cash": "CashAndCashEquivalents"}
RELEASES = {  # uuid in the DOJ API -> short id
    "ef179b36-77bb-42b4-a1fa-2156eb8169ce": "doj-2019",
    "b0638ce9-acc0-49b3-8b07-58f75dead47b": "sdny-2019",
    "e3924f18-2aae-410d-aba9-1bde2ac8066b": "doj-2023",
}
AMOUNT = re.compile(r"\$[\d,]*\d(?:\.\d+)?(?: (?:million|billion))?")

TEXT, TEXT2, RULE, RULE_STRONG = "#ECEEEC", "#C0C5C4", "#2F3334", "#4E5354"
RECORD, METHOD = "#F5B52E", "#7FB2E5"


def load(name):
    return json.loads((RAW / name).read_text(encoding="utf-8"))


def write_json(name, obj):
    (OUT / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def latest_annual(facts, tag):
    """One SEK fact per fiscal year from 20-F filings, taken from the latest filing that reports it."""
    best = {}
    for f in facts["facts"]["ifrs-full"][tag]["units"]["SEK"]:
        if f["form"] not in ("20-F", "20-F/A") or f.get("fp") != "FY":
            continue
        end = dt.date.fromisoformat(f["end"])
        if "start" in f and not 350 < (end - dt.date.fromisoformat(f["start"])).days < 380:
            continue
        if (end.month, end.day) != (12, 31):
            continue
        if end.year not in best or f["filed"] > best[end.year]["filed"]:
            best[end.year] = f
    return best


def financials():
    facts = load("companyfacts.json")
    series = {k: latest_annual(facts, tag) for k, tag in TAGS.items()}
    years = sorted(y for y in series["net_sales"] if y >= FIRST_YEAR)
    rows = []
    for y in years:
        row = {"fiscal_year": y}
        for key, by_year in series.items():
            f = by_year[y]
            row[key] = {"sek": f["val"], "bn": round(f["val"] / 1e9, 1), "accn": f["accn"], "form": f["form"], "filed": f["filed"]}
        rows.append(row)
    return {"entity": facts["entityName"], "unit": "SEK", "tags": TAGS, "taxonomy": "ifrs-full",
            "first_year": years[0], "last_year": years[-1], "rows": rows}


def plain(body):
    text = html.unescape(re.sub(r"<[^>]+>", " ", body.replace("</p>", "\n")))
    return [re.sub(r"[\s\xa0]+", " ", p).strip() for p in text.split("\n") if p.strip()]


def releases():
    out = []
    for r in load("doj-releases.json")["results"]:
        key = RELEASES.get(r["uuid"])
        if not key:
            continue
        amounts = []
        for para in plain(r["body"]):
            if para.startswith(("“", '"')):  # quoted remarks by officials are not used
                continue
            for sentence in re.split(r"(?<=\.)\s+(?=[A-Z])", para):
                if re.search(r"(?i)penalt|disgorgement|\bfine\b", sentence):
                    for a in AMOUNT.findall(sentence):
                        amounts.append({"amount": a, "sentence": sentence})
        date = dt.datetime.fromtimestamp(int(r["date"]), dt.timezone.utc).date().isoformat()
        out.append({"id": key, "title": r["title"], "date": date, "url": r["url"], "amounts": amounts})
    return sorted(out, key=lambda d: d["id"])


def filings():
    recent = load("submissions.json")["filings"]["recent"]
    rows = []
    for form, filed, period, accn in zip(recent["form"], recent["filingDate"], recent["reportDate"], recent["accessionNumber"]):
        if form == "20-F":
            rows.append({"form": form, "filed": filed, "period_end": period, "accn": accn,
                         "link": f"https://www.sec.gov/Archives/edgar/data/717826/{accn.replace('-', '')}/"})
    return sorted(rows, key=lambda d: d["filed"], reverse=True)[:5]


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


def rect(x, y, w, h, fill):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"/>'


def plate_results(rows, narrow=False):
    """narrow: the same plate laid out 320 wide for phones, so its text is not scaled down."""
    w, h, left, top, bottom = (320, 400, 40, 56, 48) if narrow else (520, 360, 46, 36, 30)
    bar, step, off = (9, 10, 3) if narrow else (14, 16, 5)
    kx, ky = (0, 20) if narrow else (left + 110, 0)  # where the second legend key goes
    lx = 0 if narrow else left
    hi, lo = 300, -50
    sy = (h - top - bottom) / (hi - lo)
    y_of = lambda v: top + (hi - v) * sy
    slot = (w - left) / len(rows)
    body = [rect(lx, 6, 10, 10, RECORD), text(lx + 16, 16, "revenue"),
            rect(kx, 6 + ky, 10, 10, METHOD), text(kx + 16, 16 + ky, "net result (below zero = loss)")]
    for v in range(lo, hi + 1, 50):
        body += [line(left, y_of(v), w, y_of(v), RULE_STRONG if v == 0 else RULE), text(left - 6, y_of(v) + 4, str(v), anchor="end")]
    for i, r in enumerate(rows):
        x = left + i * slot
        for j, (key, colour) in enumerate((("net_sales", RECORD), ("net_income", METHOD))):
            v = r[key]["bn"]
            body.append(rect(x + off + j * step, y_of(0) - max(v * sy, 1) if v >= 0 else y_of(0), bar, max(abs(v) * sy, 1), colour))
        year = f"{r['fiscal_year'] % 100:02d}" if narrow else str(r["fiscal_year"])
        body.append(text(x + slot / 2, h - 26 if narrow else h - 8, year, anchor="middle", size=13 if narrow else 12))
    if narrow:
        body.append(text(w, h - 6, f"fiscal year, {rows[0]['fiscal_year']} to {rows[-1]['fiscal_year']}", anchor="end"))
    desc = "SEK billion. " + " ".join(f"{r['fiscal_year']}: revenue {r['net_sales']['bn']}, net result {r['net_income']['bn']}." for r in rows)
    svg("plate-1-narrow.svg" if narrow else "plate-1.svg", w, h, f"Revenue and net result, fiscal years {rows[0]['fiscal_year']}-{rows[-1]['fiscal_year']} (SEK bn)", desc, body)


def plate_cash(rows):
    w, h, left, top, bottom = 520, 280, 46, 34, 30
    hi = 60
    y_of = lambda v: h - bottom - v * (h - top - bottom) / hi
    slot = (w - left) / len(rows)
    pts = [(left + slot * (i + 0.5), y_of(r["cash"]["bn"])) for i, r in enumerate(rows)]
    body = [text(left, 14, "SEK bn at 31 December")]
    for v in range(0, hi + 1, 20):
        body += [line(left, y_of(v), w, y_of(v), RULE), text(left - 6, y_of(v) + 4, str(v), anchor="end")]
    body.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="{RECORD}" stroke-width="2"/>')
    for i, ((x, y), r) in enumerate(zip(pts, rows)):
        after_fall = i > 0 and rows[i - 1]["cash"]["bn"] - r["cash"]["bn"] > 10  # label below, clear of the line
        body += [rect(x - 3, y - 3, 6, 6, RECORD), text(x, y + (20 if after_fall else -9), str(r["cash"]["bn"]), TEXT, "middle", 12),
                 text(x, h - 8, str(r["fiscal_year"]), anchor="middle", size=12)]
    desc = "SEK billion. " + " ".join(f"{r['fiscal_year']}: {r['cash']['bn']}." for r in rows)
    svg("plate-2.svg", w, h, "Cash and cash equivalents at year end (SEK bn)", desc, body)


def plate_cash_narrow(rows):
    """Phones have no room for a value over each point of a line: one bar per year instead."""
    w, x0, hi, row = 320, 44, 60, 24
    body = [text(0, 14, "SEK bn at 31 December")]
    for i, r in enumerate(rows):
        y = 28 + i * row
        v = r["cash"]["bn"]
        end = x0 + v / hi * 230
        body += [text(0, y + 12, str(r["fiscal_year"])), rect(x0, y + 1, end - x0, 14, RECORD), text(end + 8, y + 12, str(v), TEXT)]
    desc = "SEK billion. " + " ".join(f"{r['fiscal_year']}: {r['cash']['bn']}." for r in rows)
    svg("plate-2-narrow.svg", w, 28 + len(rows) * row, "Cash and cash equivalents at year end (SEK bn)", desc, body)


def plate_resolutions(doj):
    def has(key, amount):
        assert any(a["amount"] == amount for d in doj if d["id"] == key for a in d["amounts"]), (key, amount)
        return amount

    events = [
        ("December 2019", "Deferred prosecution agreement", [
            (has("sdny-2019", "$520,650,432"), "criminal penalty"),
            (has("sdny-2019", "$539,920,000"), "to the SEC: disgorgement and interest"),
            (has("sdny-2019", "$1,060,570,432"), "total, as stated in the release"),
        ]),
        ("March 2023", "Plea agreement after breach", [(has("doj-2023", "$206,728,848"), "additional criminal penalty")]),
    ]
    # 360 wide with text of 14 and up, so it stays at 12 px or more on a 375 px screen.
    w, y = 360, 6
    body = []
    for date, name, items in events:
        height = 44 + 54 * len(items)
        body += [rect(0, y, 4, height, RECORD), text(16, y + 16, date.upper(), TEXT2, size=14), text(16, y + 37, name, TEXT, size=16)]
        for i, (amount, label) in enumerate(items):
            top = y + 50 + 54 * i
            body += [text(16, top + 17, amount, TEXT, size=18), text(16, top + 37, label, size=14)]
        y += height + 24
    desc = " ".join(f"{date}: {name}. " + "; ".join(f"{a}, {b}" for a, b in items) + "." for date, name, items in events)
    svg("plate-3.svg", w, y - 16, "Two US resolutions", desc, body)


# Each fact the page takes from the annual report, with a short phrase the filing must contain.
# A group in the phrase is the number the page states.
FILING_FACTS = {
    "iraq_disclosed": r"In February 2022, Ericsson publicly disclosed",
    "doj_open": r"there will not be any conclusive determinations on the outcome until the investigation is completed",
    "suit_1": r"In August 2022, a civil lawsuit was filed",
    "suit_2": r"In February 2024, a second civil lawsuit",
    "suit_3": r"In November 2025, a third civil lawsuit",
    "suits_stayed": r"stayed the proceedings in this matter pending its decision on the motions to dismiss",
    "swedish_suits": r"Beginning on August 4, 2023, a number of civil lawsuits",
    "swedish_claimants": r"(\d+) claimants have filed suit",
    "china": r"In April 2019, Ericsson was informed by China",
    "vonage_2023_bn": r"In 2023 an impairment charge of goodwill attributed to the acquisition of Vonage by SEK . ([\d.]+) billion",
    "vonage_2024_bn": r"In 2024 impairment charges attributed to the acquisition of Vonage were made for intangibles and goodwill by SEK . ([\d.]+) billion",
}


# The matters the annual report lists as open. Each group needs all of its facts to be found in the filing.
OPEN_MATTERS = (("doj_open",), ("suit_1", "suit_2", "suit_3"), ("swedish_suits",), ("china",))
# The US resolutions: each release belongs to one of them.
RESOLUTION_OF = {"doj-2019": "agreement-2019", "sdny-2019": "agreement-2019", "doj-2023": "plea-2023"}


def filing():
    text_ = re.sub(r"\s+", " ", " ".join(plain((RAW / "20f-2025-exhibit.htm").read_text(encoding="utf-8", errors="replace"))))
    out = {}
    for key, pattern in FILING_FACTS.items():
        m = re.search(pattern, text_)
        assert m, f"not found in the filing: {key}"
        out[key] = float(m.group(1)) if m.groups() else True
    out["open_matters"] = sum(all(out[k] for k in group) for group in OPEN_MATTERS)
    return out


def main():
    OUT.mkdir(exist_ok=True)
    fin, doj = financials(), releases()
    filed = filing()
    filed["us_resolutions"] = len({RESOLUTION_OF[d["id"]] for d in doj})
    write_json("filing.json", filed)
    write_json("financials.json", fin)
    write_json("doj.json", doj)
    write_json("filings.json", filings())
    plate_results(fin["rows"])
    plate_results(fin["rows"], narrow=True)
    plate_cash_narrow(fin["rows"])
    plate_resolutions(doj)
    plate_cash(fin["rows"])
    PUBLIC.mkdir(parents=True, exist_ok=True)
    for p in OUT.glob("plate-*.svg"):
        shutil.copy2(p, PUBLIC / p.name)


if __name__ == "__main__":
    main()
