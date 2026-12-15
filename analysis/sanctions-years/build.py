"""When today's US list entries were first published, and how many carry a registry or tax number.
Reads the file ../sanctions-lag downloaded. Only counts are kept. Run: python -I build.py"""
import collections
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import plate_kit as k  # noqa: E402

SOURCE = HERE.parent / "sanctions-lag" / "raw" / "us.xml"
# Words that mark a company registry or tax identifier in OFAC's document type names. A bare "License" is left out.
NUMBER_WORDS = ("registr", "tax", "company", "business", "commerc", "chamber of comm", "v.a.t", "r.f.c", "rfc", "ruc", "nit #",
                "rif #", "c.i.f", "social credit", "folio mercantil", "government gazette", "legal entity", "entity code",
                "matricula", "enterprise number", "trade license", "c.r. no", "c.i.n", "rtn", "organization code", "national id",
                "identification number", "fein")


def analyse():
    years, kinds, organisations, numbered = collections.Counter(), collections.Counter(), 0, 0
    for _, el in ET.iterparse(SOURCE, events=("end",)):
        tag = el.tag.split("}")[-1]
        if tag != "entity":
            continue
        ns = el.tag[: -len(tag)]
        kind = el.findtext(f"{ns}generalInfo/{ns}entityType") or "Unknown"
        dates = [x.get("datePublished") for x in el.iter(f"{ns}sanctionsList") if x.get("datePublished")]
        kinds[kind] += 1
        if dates:
            years[min(dates)[:4]] += 1
        if kind == "Entity":
            organisations += 1
            types = [(d.findtext(f"{ns}type") or "").lower() for d in el.iter(f"{ns}identityDocument")]
            numbered += any(w in t for t in types for w in NUMBER_WORDS if "vessel" not in t)
        el.clear()
    total = sum(years.values())
    recent = sum(v for y, v in years.items() if y >= "2022")
    return {"entries": total, "kinds": dict(kinds.most_common()), "years": dict(sorted(years.items())),
            "since_2022": recent, "since_2022_percent": round(100 * recent / total),
            "organisations": organisations, "organisations_with_number": numbered,
            "organisations_with_number_percent": round(100 * numbered / organisations)}


def plate(s):
    w, left, right, row = 320, 44, 262, 17
    years = [y for y in s["years"] if y >= "2001"]
    earlier = sum(v for y, v in s["years"].items() if y < "2001")
    values = ([("earlier", earlier)] if earlier else []) + [(y, s["years"][y]) for y in years]
    top = max(v for _, v in values)
    body = [k.text(0, 14, "Entries on the list by year first published")]
    for i, (label, v) in enumerate(values):
        y = 26 + i * row
        body += [k.text(0, y + 10, label, size=11), k.rect(left, y + 1, max(v / top * (right - left), 1), 11, k.RECORD),
                 k.text(w, y + 10, f"{v:,}", k.TEXT, "end", 11)]
    k.svg(HERE, "years.svg", w, 30 + len(values) * row, "US list entries by year first published",
          " ".join(f"{label}: {v}." for label, v in values), body, "sanctions-list")


def main():
    s = analyse()
    k.write_json(HERE, "summary.json", s)
    plate(s)


if __name__ == "__main__":
    main()
