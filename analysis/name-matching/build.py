"""How often does a Cyrillic organisation name on the UK Sanctions List find its own Latin spelling?
Reads ../ownership-screen/raw/uk.xml (run that folder's fetch.py first). Organisations only, no people.
Run: python -I build.py"""
import difflib
import json
import re
import shutil
import sys
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
RAW, OUT = HERE.parent / "ownership-screen" / "raw" / "uk.xml", HERE / "out"
PUBLIC = HERE.parents[1] / "public" / "work" / "name-matching"
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "ownership-screen"))  # python -I leaves it off the path
import screen  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # python -I leaves it off the path
import plate_theme  # noqa: E402

# One Latin spelling per Cyrillic letter, close to the common passport style. Includes Belarusian and Ukrainian.
TABLE = str.maketrans({
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "e", "ж": "zh", "з": "z", "и": "i",
    "й": "y", "к": "k", "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t",
    "у": "u", "ф": "f", "х": "kh", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "shch", "ъ": "", "ы": "y", "ь": "",
    "э": "e", "ю": "yu", "я": "ya", "і": "i", "ї": "yi", "є": "ye", "ґ": "g", "ў": "u"})
# Russian words and abbreviations that only say what kind of body it is.
FORMS = [r"общество с ограниченной ответственностью", r"публичное акционерное общество",
         r"открытое акционерное общество", r"закрытое акционерное общество", r"акционерное общество",
         r"\bооо\b", r"\bпао\b", r"\bоао\b", r"\bзао\b", r"\bао\b"]
STEPS = ["Spell it out letter by letter", "Also drop Russian legal forms", "Also allow words in any order",
         "Also allow close spellings"]
CLOSE = 0.85  # difflib ratio on the sorted words
OVERLAP = 0.8  # shared words

TEXT, TEXT2, RULE_STRONG, RECORD, IMAGE = "#ECEEEC", "#C0C5C4", "#4E5354", "#F5B52E", "#F07C90"


def is_cyrillic(s):
    letters = [c for c in s if c.isalpha()]
    return bool(letters) and sum(unicodedata.name(c, "").startswith("CYRILLIC") for c in letters) > len(letters) / 2


def latin(name, drop_forms):
    s = name.casefold()
    if drop_forms:
        for f in FORMS:
            s = re.sub(f, " ", s)
    return screen.normalise(s.translate(TABLE))


def sort_words(s):
    return " ".join(sorted(s.split()))


def matches(cyr, step, names):
    """Ids of the entries that a Cyrillic name matches under the rules up to this step."""
    q = latin(cyr, step >= 1)
    if not q:
        return set()
    found = {key for key, n, _ in names if n == q}
    if step >= 2:
        found |= {key for key, n, _ in names if len(q.split()) > 1 and screen.jaccard(q, n) >= OVERLAP}
    if step >= 3:
        m = difflib.SequenceMatcher(autojunk=False)
        m.set_seq2(sort_words(q))
        for key, _, s in names:
            if key not in found:
                m.set_seq1(s)
                if m.real_quick_ratio() >= CLOSE and m.quick_ratio() >= CLOSE and m.ratio() >= CLOSE:
                    found.add(key)
    return found


def percent(part, whole):
    return round(100 * part / whole, 1)


def plate(name, w, rows):
    body = [f'<rect x="0" y="6" width="10" height="10" fill="{RECORD}"/>',
            f'<text x="16" y="16">found its own entry</text>',
            f'<rect x="0" y="24" width="10" height="10" fill="{IMAGE}"/>',
            f'<text x="16" y="34">also matched another entry</text>']
    y = 56
    for r in rows:
        body.append(f'<text x="0" y="{y}" fill="{TEXT}">{escape(r["step"])}</text>')
        body.append(f'<rect x="0.5" y="{y + 7.5}" width="{w - 71}" height="11" fill="none" stroke="{RULE_STRONG}"/>')
        body.append(f'<rect x="0.5" y="{y + 7.5}" width="{(w - 71) * r["found_percent"] / 100:.1f}" height="11" fill="{RECORD}"/>')
        body.append(f'<text x="{w}" y="{y + 17}" text-anchor="end">{r["found_percent"]}%</text>')
        other_w = max((w - 71) * r["other_percent"] / 100, 1)
        body.append(f'<rect x="0.5" y="{y + 22}" width="{other_w:.1f}" height="7" fill="{IMAGE}"/>')
        body.append(f'<text x="{other_w + 8:.1f}" y="{y + 31}">{r["other"]}</text>')
        y += 56
    desc = " ".join(f"{r['step']}: {r['found_percent']} percent found, {r['other']} names also matched another entry." for r in rows)
    h = y - 16
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
         f'font-family="Host Grotesk, system-ui, sans-serif" font-size="13" fill="{TEXT2}">\n'
         f"<title>Cyrillic names that found their Latin spelling</title>\n<desc>{escape(desc)}</desc>\n"
         + "\n".join(body) + "\n</svg>\n")
    (OUT / name).write_text(plate_theme.apply(s), encoding="utf-8", newline="\n")
    return h


def write_json(name, obj):
    (OUT / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def main():
    OUT.mkdir(exist_ok=True)
    entries = screen.uk(RAW)
    names = []
    for key, e in entries.items():
        for n in e["names"]:
            q = screen.normalise(n)
            if q:
                names.append((key, q, sort_words(q)))

    pairs = []  # (entry id, one Cyrillic name)
    for d in ET.parse(RAW).getroot().iter("Designation"):
        if d.findtext("IndividualEntityShip") != "Entity":
            continue
        seen = set()
        for x in d.findall("./NonLatinNames/NonLatinName"):
            s = (x.findtext("NameNonLatinScript") or "").strip()
            if is_cyrillic(s) and s.casefold() not in seen:
                seen.add(s.casefold())
                pairs.append((d.findtext("UniqueID"), s))

    rows, last = [], []
    for i, label in enumerate(STEPS):
        results = [matches(cyr, i, names) for _, cyr in pairs]
        own = [key in r for (key, _), r in zip(pairs, results)]
        other = [bool(r - {key}) for (key, _), r in zip(pairs, results)]
        rows.append({"step": label, "found": sum(own), "found_percent": percent(sum(own), len(pairs)),
                     "other": sum(other), "other_percent": percent(sum(other), len(pairs))})
        last = own
        print(rows[-1])

    ids = {key for key, _ in pairs}
    found_ids = {key for (key, _), ok in zip(pairs, last) if ok}
    write_json("summary.json", {
        "organisations": len(entries), "organisations_with_cyrillic": len(ids), "cyrillic_names": len(pairs),
        "latin_names": len(names), "steps": rows, "close_ratio": CLOSE, "word_overlap": OVERLAP,
        "close_ratio_percent": round(CLOSE * 100), "word_overlap_percent": round(OVERLAP * 100),
        "names_missed": len(pairs) - rows[-1]["found"],
        "missed_percent": percent(len(pairs) - rows[-1]["found"], len(pairs)),
        "organisations_never_found": len(ids - found_ids),
        "organisations_never_found_percent": percent(len(ids - found_ids), len(ids))})

    heights = {plate("plate-1.svg", 520, rows), plate("plate-1-narrow.svg", 320, rows)}
    PUBLIC.mkdir(parents=True, exist_ok=True)
    for f in OUT.glob("plate-*.svg"):
        shutil.copyfile(f, PUBLIC / f.name)
    print(heights, (OUT / "summary.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
