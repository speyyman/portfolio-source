"""What each looser spelling threshold buys: more right entries found, and how many wrong ones come with them.
Uses the rules and the list from ../name-matching. Run: python -I build.py"""
import difflib
import importlib.util
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import plate_kit as k  # noqa: E402

spec = importlib.util.spec_from_file_location("matching", HERE.parent / "name-matching" / "build.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

THRESHOLDS = (95, 90, 85, 80, 75, 70)  # percent alike


def load():
    names = []
    for key, e in m.screen.uk(m.RAW).items():
        for n in e["names"]:
            q = m.screen.normalise(n)
            if q:
                names.append((key, q, m.sort_words(q)))
    pairs = []
    for d in ET.parse(m.RAW).getroot().iter("Designation"):
        if d.findtext("IndividualEntityShip") != "Entity":
            continue
        seen = set()
        for x in d.findall("./NonLatinNames/NonLatinName"):
            s = (x.findtext("NameNonLatinScript") or "").strip()
            if m.is_cyrillic(s) and s.casefold() not in seen:
                seen.add(s.casefold())
                pairs.append((d.findtext("UniqueID"), s))
    return names, pairs


def scores(cyr, names):
    """{entry id: best likeness} for one name. Entries the word rules already match score 1."""
    best = {key: 1.0 for key in m.matches(cyr, 2, names)}
    q = m.latin(cyr, True)
    if not q:
        return best
    floor = min(THRESHOLDS) / 100
    s = difflib.SequenceMatcher(autojunk=False)
    s.set_seq2(m.sort_words(q))
    for key, _, listed in names:
        if best.get(key) == 1.0:
            continue
        s.set_seq1(listed)
        if s.real_quick_ratio() >= floor and s.quick_ratio() >= floor:
            r = s.ratio()
            if r >= floor:
                best[key] = max(best.get(key, 0), r)
    return best


def analyse():
    names, pairs = load()
    scored = [(own, scores(cyr, names)) for own, cyr in pairs]
    rows = []
    for t in THRESHOLDS:
        right = sum(found.get(own, 0) >= t / 100 for own, found in scored)
        wrong = sum(v >= t / 100 for own, found in scored for key, v in found.items() if key != own)
        rows.append({"threshold": t, "found": right, "found_percent": round(100 * right / len(pairs), 1),
                     "wrong": wrong, "wrong_per_100_right": round(100 * wrong / right)})
    return {"cyrillic_names": len(pairs), "rows": rows}


def plate(s):
    w, left, right = 320, 62, 180
    body = [k.text(0, 14, "alike", size=11), k.text(left, 14, "right entry found", size=11), k.text(w, 14, "wrong per 100 right", anchor="end", size=11)]
    y = 26
    for r in s["rows"]:
        body += [k.text(0, y + 12, f"{r['threshold']}%", k.TEXT), k.rect(left, y + 2, r["found_percent"] / 100 * (right - left), 13, k.RECORD),
                 k.text(right + 6, y + 13, f"{r['found_percent']}%", k.TEXT, size=12), k.text(w, y + 13, r["wrong_per_100_right"], k.TEXT, "end")]
        y += 24
    k.svg(HERE, "threshold.svg", w, y, "What a looser spelling threshold buys",
          " ".join(f"At {r['threshold']}%: {r['found_percent']}% found, {r['wrong_per_100_right']} wrong entries per 100 right." for r in s["rows"]),
          body, "name-matching")


def main():
    s = analyse()
    k.write_json(HERE, "summary.json", s)
    plate(s)


if __name__ == "__main__":
    main()
