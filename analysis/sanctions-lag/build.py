"""Match Russian organisations across the US, UK and EU lists by tax number. Run: python -I build.py

Only entries for organisations are read. No personal record is opened and no name is written out."""
import csv
import datetime as dt
import re
import statistics
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw"
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "ownership-screen"))
import plate_kit as k  # noqa: E402
from screen import normalise  # noqa: E402

PAGE = "sanctions-lag"
START = dt.date(2022, 2, 24)
LISTS = {"us": ("US", k.RECORD), "uk": ("UK", k.METHOD), "eu": ("EU", k.IMAGE)}
PAIRS = (("us", "uk"), ("us", "eu"), ("uk", "eu"))
csv.field_size_limit(10_000_000)


def valid_inn(s):
    """Ten digits with the right check digit: the Russian tax number of an organisation."""
    if not re.fullmatch(r"\d{10}", s):
        return False
    total = sum(w * int(d) for w, d in zip((2, 4, 10, 3, 5, 9, 4, 6, 8), s))
    return total % 11 % 10 == int(s[9])


def inns(text):
    return {m for m in re.findall(r"(?<!\d)\d{10}(?!\d)", text or "") if valid_inn(m)}


def entry(date, numbers, names):
    return {"date": date, "inns": set(numbers), "names": {normalise(n) for n in names if n} - {""}}


def read_us(path):
    out = {}
    for _, el in ET.iterparse(path, events=("end",)):
        tag = el.tag.split("}")[-1]
        if tag != "entity":
            continue
        ns = el.tag[: -len(tag)]
        if (el.findtext(f"{ns}generalInfo/{ns}entityType") or "") == "Entity":
            dates = [x.get("datePublished") for x in el.iter(f"{ns}sanctionsList") if x.get("datePublished")]
            numbers = set()
            for doc in el.iter(f"{ns}identityDocument"):
                if "tax id" in (doc.findtext(f"{ns}type") or "").lower() and doc.findtext(f"{ns}issuingCountry") == "Russia":
                    numbers |= inns(doc.findtext(f"{ns}documentNumber"))
            if dates:
                out[el.get("id")] = entry(dt.date.fromisoformat(min(dates)[:10]), numbers,
                                          [n.text for n in el.iter(f"{ns}formattedFullName")])
        el.clear()
    return out


def read_uk(path):
    out = {}
    for d in ET.parse(path).getroot().iter("Designation"):
        if d.findtext("IndividualEntityShip") != "Entity" or not d.findtext("DateDesignated"):
            continue
        names = [" ".join((n.findtext(f"Name{i}") or "").strip() for i in range(1, 7)).strip() for n in d.findall("./Names/Name")]
        numbers = set()
        if "russia" in (d.findtext("RegimeName") or "").lower():
            for el in d.iter():
                if "registrationnumber" in el.tag.lower():
                    for t in el.itertext():
                        numbers |= inns(t)
        out[d.findtext("UniqueID")] = entry(dt.datetime.strptime(d.findtext("DateDesignated"), "%d/%m/%Y").date(), numbers, names)
    return out


def read_eu(path):
    out = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f, delimiter=";"):
            if row["Entity_SubjectType"] != "E":
                continue
            e = out.setdefault(row["Entity_LogicalId"], {"date": None, "inns": set(), "names": set()})
            # The regulation date is that of the latest change, so it cannot stand in for a missing listing date.
            if row["Entity_DesignationDate"]:
                day = dt.date.fromisoformat(row["Entity_DesignationDate"][:10])
                e["date"] = min(e["date"] or day, day)
            if row["NameAlias_WholeName"]:
                e["names"] |= {normalise(row["NameAlias_WholeName"])} - {""}
            if row["Identification_CountryIso2Code"] == "RU":
                e["inns"] |= inns(row["Identification_Number"])
    return out


def dated(entries):
    return {key: e for key, e in entries.items() if e["date"]}


def by_inn(entries):
    """{tax number: its earliest listing and every record that carries it}."""
    out = {}
    for key, e in entries.items():
        for inn in e["inns"]:
            r = out.setdefault(inn, {"date": e["date"], "ids": [], "names": set()})
            r["date"] = min(r["date"], e["date"])
            r["ids"].append(key)
            r["names"] |= e["names"]
    return out


def analyse(everything):
    lists = {key: dated(v) for key, v in everything.items()}
    listed = {key: by_inn(v) for key, v in lists.items()}
    since = {key: {inn: r for inn, r in v.items() if r["date"] >= START} for key, v in listed.items()}
    union = set().union(*since.values())
    combos = {}
    for inn in union:
        combo = "+".join(key for key in LISTS if inn in since[key])
        combos[combo] = combos.get(combo, 0) + 1
    pairs, matches = {}, []
    for a, b in PAIRS:
        shared = sorted(set(since[a]) & set(since[b]))
        lags = [(since[b][i]["date"] - since[a][i]["date"]).days for i in shared]
        later = [d for d in lags if d > 0]
        quartiles = statistics.quantiles(later, n=4) if len(later) > 1 else [0, 0, 0]
        same_name = sum(bool(since[a][i]["names"] & since[b][i]["names"]) for i in shared)
        pairs[f"{a}_{b}"] = {"shared": len(shared), "second_later": len(later), "first_later": sum(d < 0 for d in lags),
                             "same_day": sum(d == 0 for d in lags), "median_later_days": statistics.median(later) if later else 0,
                             "quarter_days": [round(quartiles[0]), round(quartiles[2])],
                             "median_all_days": statistics.median(lags) if lags else 0,
                             "names_agree": same_name, "names_agree_percent": round(100 * same_name / len(shared)) if shared else 0}
        matches += [{"pair": f"{a}_{b}", "inn": i, "days": d, a: since[a][i]["ids"], b: since[b][i]["ids"]} for i, d in zip(shared, lags)]
    months = {}
    for key, entries in lists.items():
        for e in entries.values():
            if e["date"] >= START:
                m = e["date"].strftime("%Y-%m")
                months.setdefault(m, dict.fromkeys(LISTS, 0))[key] += 1
    counts = {key: {"organisations": len(everything[key]), "undated": len(everything[key]) - len(lists[key]), "organisations_since": sum(e["date"] >= START for e in lists[key].values()),
                    "with_tax_number_since": len(since[key])} for key in LISTS}
    # Organisations the US listed since the start date that the other list does not hold by tax number.
    counts_all = {"union": len(union), "all_three": combos.get("us+uk+eu", 0),
                  "us_not_on_eu": combos.get("us", 0) + combos.get("us+uk", 0),
                  "us_not_on_uk": combos.get("us", 0) + combos.get("us+eu", 0)}
    return {"counts": counts, "totals": counts_all, "combinations": dict(sorted(combos.items(), key=lambda i: -i[1])),
            "pairs": pairs, "months": dict(sorted(months.items()))}, matches


def combo_label(c):
    return " and ".join(LISTS[x][0] for x in c.split("+")) + ("" if "+" in c else " only")


def plate_overlap(s):
    w, left, right = 320, 118, 270
    top = max(s["combinations"].values())
    body, y = [k.text(0, 14, "Russian organisations by list")], 26
    for c, n in s["combinations"].items():
        body += [k.text(0, y + 12, combo_label(c)), k.rect(left, y + 2, max(n / top * (right - left), 1), 13, k.RECORD),
                 k.text(w, y + 13, f"{n:,}", k.TEXT, "end")]
        y += 24
    k.svg(HERE, "overlap.svg", w, y, "Russian organisations on each combination of lists",
          " ".join(f"{combo_label(c)}: {n}." for c, n in s["combinations"].items()), body, PAGE)


def plate_lags(s, matches, narrow):
    w = 320 if narrow else 600
    lo, hi = min(m["days"] for m in matches), max(m["days"] for m in matches)
    lo, hi = -365 * -(lo // 365), 365 * -(-hi // 365)
    left, right = 10, w - 10
    sx = lambda d: left + (d - lo) * (right - left) / (hi - lo)
    body, desc, y = [], [], 0
    for a, b in PAIRS:
        p = s["pairs"][f"{a}_{b}"]
        an, bn = LISTS[a][0], LISTS[b][0]
        body += [k.text(0, y + 16, f"{an}-{bn} pair: {p['shared']} on both", k.TEXT),
                 k.text(0, y + 33, f"{an} first {p['second_later']}, {bn} first {p['first_later']}, same day {p['same_day']}", size=12),
                 k.line(sx(0), y + 40, sx(0), y + 104, k.RULE_STRONG, 2)]
        stack = {}
        for m in sorted((m for m in matches if m["pair"] == f"{a}_{b}"), key=lambda m: m["days"]):
            bin_ = round(sx(m["days"]) / 4)
            n = stack.get(bin_, 0)
            stack[bin_] = n + 1
            # Stack dots up and down from the middle so a crowded day reads as a column.
            offset = (n + 1) // 2 * (1 if n % 2 else -1) * 4
            body.append(k.dot(bin_ * 4, y + 72 + max(-30, min(30, offset)), 1.8, k.RECORD))
        desc.append(f"{an}-{bn} pair: {p['shared']} on both, {bn} later in {p['second_later']}, {an} later in {p['first_later']}, same day in {p['same_day']}.")
        y += 118
    step = 365 * (2 if narrow else 1)
    for d in range(lo, hi + 1, step):
        body += [k.line(sx(d), y - 8, sx(d), y - 3, k.RULE_STRONG),
                 k.text(min(max(sx(d), 14), w - 16), y + 10, f"{d // 365:+d}y" if d else "0", anchor="middle", size=12)]
    body.append(k.text(0, y + 30, "right of the line: the second list was later", size=12))
    k.svg(HERE, "lags-narrow.svg" if narrow else "lags.svg", w, y + 38, "Days between the first and second listing", " ".join(desc), body, PAGE)


def plate_months(s, narrow):
    w = 320 if narrow else 600
    months, cursor = [], START.replace(day=1)
    last = max(s["months"])
    while cursor.strftime("%Y-%m") <= last:
        months.append(cursor.strftime("%Y-%m"))
        cursor = (cursor + dt.timedelta(days=32)).replace(day=1)
    top = max(max(v.values()) for v in s["months"].values())
    left, ph = 36, 96
    slot = (w - left) / len(months)
    body, desc = [], []
    for n, (key, (name, colour)) in enumerate(LISTS.items()):
        y0 = n * ph
        base = y0 + ph - 12
        body += [k.text(0, y0 + 14, f"{name}: organisations listed each month", k.TEXT), k.line(left, base, w, base),
                 k.text(left - 5, base - 58 + 4, top, anchor="end", size=11), k.line(left, base - 58, w, base - 58, k.RULE)]
        for i, m in enumerate(months):
            v = s["months"].get(m, {}).get(key, 0)
            if v:
                body.append(k.rect(left + i * slot, base - v / top * 58, max(slot - 1, 1), v / top * 58, colour))
        desc.append(f"{name}: " + ", ".join(f"{m} {s['months'][m][key]}" for m in months if s["months"].get(m, {}).get(key)) + ".")
    for i, m in enumerate(months):
        if m.endswith("-01"):
            body.append(k.text(left + i * slot, len(LISTS) * ph + 8, m[:4], size=11))
    k.svg(HERE, "months-narrow.svg" if narrow else "months.svg", w, len(LISTS) * ph + 14, "Organisations listed each month since February 2022",
          " ".join(desc), body, PAGE)


def load():
    return {"us": read_us(RAW / "us.xml"), "uk": read_uk(RAW / "uk.xml"), "eu": read_eu(RAW / "eu.csv")}


def main():
    summary, matches = analyse(load())
    k.write_json(HERE, "summary.json", summary)
    k.write_json(HERE, "matches.json", matches)
    plate_overlap(summary)
    for narrow in (False, True):
        plate_lags(summary, matches, narrow)
        plate_months(summary, narrow)


if __name__ == "__main__":
    main()
