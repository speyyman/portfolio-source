"""Compare UCDP's preliminary 2025 counts with the final ones, by country and event. Run: python -I build.py"""
import csv
import io
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw"
sys.path.insert(0, str(HERE.parent))
import plate_kit as k  # noqa: E402

YEAR = "2025"
CANDIDATE = ["GEDEvent_v25_01_25_09.csv", "GEDEvent_v25_0_10.csv", "GEDEvent_v25_0_11.csv", "GEDEvent_v25_0_12.csv"]
SHORT = {"DR Congo (Zaire)": "DR Congo", "Myanmar (Burma)": "Myanmar", "Russia (Soviet Union)": "Russia",
         "Yemen (North Yemen)": "Yemen", "United States of America": "United States"}
csv.field_size_limit(10_000_000)


def take(rows):
    """{event id: (country, best estimate)} for the year."""
    return {r["id"]: (SHORT.get(r["country"], r["country"]), int(r["best"])) for r in rows if r["year"] == YEAR}


def load():
    candidate = {}
    for name in CANDIDATE:  # a later monthly file replaces an event it repeats
        with open(RAW / name, encoding="utf-8-sig", newline="") as f:
            candidate.update(take(csv.DictReader(f)))
    with zipfile.ZipFile(RAW / "ged261-csv.zip") as z, z.open(z.namelist()[0]) as f:
        final = take(csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig", newline="")))
    return candidate, final


def compare(candidate, final):
    """The change in deaths, split into events dropped, events added and the same events re-estimated."""
    def row():
        return dict.fromkeys(("candidate_events", "candidate_deaths", "final_events", "final_deaths",
                              "dropped_events", "dropped_deaths", "added_events", "added_deaths", "kept_events", "kept_change"), 0)
    world, by = row(), {}
    for event in candidate.keys() | final.keys():
        c, f = candidate.get(event), final.get(event)
        if c and f and c[0] == f[0]:
            parts = [(c[0], c, f)]
        else:  # an event moved to another country counts as dropped from one and added to the other
            parts = [(x[0], x if x is c else None, x if x is f else None) for x in (c, f) if x]
        for country, before, after in parts:
            for t in (world, by.setdefault(country, row())):
                if before:
                    t["candidate_events"] += 1
                    t["candidate_deaths"] += before[1]
                if after:
                    t["final_events"] += 1
                    t["final_deaths"] += after[1]
                if before and after:
                    t["kept_events"] += 1
                    t["kept_change"] += after[1] - before[1]
                elif before:
                    t["dropped_events"] += 1
                    t["dropped_deaths"] += before[1]
                else:
                    t["added_events"] += 1
                    t["added_deaths"] += after[1]
    for t in [world, *by.values()]:
        t["change_percent"] = round(100 * (t["final_deaths"] - t["candidate_deaths"]) / t["candidate_deaths"], 1) if t["candidate_deaths"] else 0
    return world, by


def summary(world, by):
    top = sorted(by, key=lambda c: -max(by[c]["final_deaths"], by[c]["candidate_deaths"]))[:12]
    large = [c for c in by if max(by[c]["final_deaths"], by[c]["candidate_deaths"]) >= 1000]
    return {"year": int(YEAR), "world": world, "top": {c: by[c] for c in top}, "countries_over_1000": len(large),
            "large_up": sum(by[c]["change_percent"] > 25 for c in large), "large_down": sum(by[c]["change_percent"] < -25 for c in large),
            "large_up_names": sorted((c for c in large if by[c]["change_percent"] > 25), key=lambda c: -by[c]["change_percent"]),
            "large_down_names": sorted((c for c in large if by[c]["change_percent"] < -25), key=lambda c: by[c]["change_percent"])}


def plate_pairs(s):
    w, left, right = 320, 96, 262
    top = max(max(r["candidate_deaths"], r["final_deaths"]) for r in s["top"].values())
    body = [k.rect(0, 4, 10, 10, k.NEUTRAL), k.text(16, 14, "first count"), k.rect(120, 4, 10, 10, k.RECORD), k.text(136, 14, "final count")]
    y = 28
    for country, r in s["top"].items():
        body.append(k.text(0, y + 14, country[:12], k.TEXT, size=12))
        for j, (key, colour) in enumerate((("candidate_deaths", k.NEUTRAL), ("final_deaths", k.RECORD))):
            v = r[key]
            body += [k.rect(left, y + j * 12, max(v / top * (right - left), 1), 10, colour),
                     k.text(w, y + j * 12 + 9, f"{v:,}", k.TEXT if j else k.TEXT2, "end", 11)]
        y += 32
    k.svg(HERE, "pairs.svg", w, y, "Deaths recorded in 2025, first count and final count",
          " ".join(f"{c}: {r['candidate_deaths']} then {r['final_deaths']}." for c, r in s["top"].items()), body)


def plate_split(s):
    """Where the difference comes from. The five countries that moved most share one scale. The world is numbers only."""
    w = 320
    moved = sorted(s["top"], key=lambda c: -abs(s["top"][c]["final_deaths"] - s["top"][c]["candidate_deaths"]))[:5]
    keys = (("added_deaths", "events added", k.RECORD, 1), ("dropped_deaths", "events dropped", k.IMAGE, -1),
            ("kept_change", "same events, new figure", k.METHOD, 1))
    scale = max(abs(sign * s["top"][c][key]) for c in moved for key, _, _, sign in keys)
    body, desc, y = [], [], 0
    body.append(k.text(0, y + 14, "All countries (numbers only)", k.TEXT))
    y += 20
    for key, label, _, sign in keys:
        body += [k.text(0, y + 10, label, size=11), k.text(w, y + 10, f"{sign * s['world'][key]:+,}", k.TEXT, "end", 11)]
        y += 15
    desc.append("All countries: " + ", ".join(f"{label} {sign * s['world'][key]:+}" for key, label, _, sign in keys) + ".")
    y += 12
    for name in moved:
        r = s["top"][name]
        body.append(k.text(0, y + 14, name, k.TEXT))
        y += 20
        for key, label, colour, sign in keys:
            v, x = sign * r[key], 190
            width = abs(v) / scale * 62
            body += [k.text(0, y + 10, label, size=11), k.rect(x if v >= 0 else x - width, y + 1, max(width, 1), 10, colour),
                     k.text(w, y + 10, f"{v:+,}", k.TEXT, "end", 11)]
            y += 15
        body.append(k.line(190, y - 45, 190, y - 4, k.RULE_STRONG))
        desc.append(f"{name}: " + ", ".join(f"{label} {sign * r[key]:+}" for key, label, _, sign in keys) + ".")
        y += 12
    k.svg(HERE, "split.svg", w, y - 8, "Where the change in deaths comes from",
          " ".join(desc) + " The five countries share one scale. The world row gives numbers only.", body)


def main():
    world, by = compare(*load())
    s = summary(world, by)
    k.write_json(HERE, "countries.json", by)
    k.write_json(HERE, "summary.json", s)
    plate_pairs(s)
    plate_split(s)


if __name__ == "__main__":
    main()
