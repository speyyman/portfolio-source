"""Reviewer checks for the Ericsson entry. Exit code 0 when all pass. Run after fetch.py and build.py."""
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))  # python -I leaves the script folder off the path
sys.path.insert(0, str(HERE.parent))
import build  # noqa: E402

MD = HERE.parents[1] / "src" / "content" / "work" / "ericsson-due-diligence.md"
failures = []


def check(ok, label):
    print(("PASS " if ok else "FAIL ") + label)
    if not ok:
        failures.append(label)


def numbers(text):
    return {float(m.replace(",", "")) for m in re.findall(r"(?<![\w.])\d(?:[\d,]*\d)?(?:\.\d+)?(?![\w])", text)}


def prose_numbers(md):
    """Numbers claimed by the page. Left out: the Sources section, links, tags, dates, years, accession and
    CIK numbers, form names, plate numbers, the licence version."""
    md = md.split("\n## Sources")[0]
    md = re.sub(r"<sup>.*?</sup>|<[^>]+>|\]\([^)]*\)|https?://\S+|analysis/\S+", " ", md)
    md = re.sub(r"\d{10}-\d{2}-\d{6}", " ", md)  # accession numbers, before the date pattern
    months = "January|February|March|April|May|June|July|August|September|October|November|December"
    md = re.sub(rf"\b\d{{1,2}} (?:{months})\b|\d{{4}}-\d{{2}}-\d{{2}}|\b(?:19|20)\d{{2}}\b", " ", md)
    md = re.sub(r"(?i)\bplate[- ]\d+|\bplates: \d+|\border: \d+|CC BY 4\.0|\b20-F(?:/A)?|\bCIK \d+|\bFAQ \d+", " ", md)
    return numbers(md)


def main():
    out = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (HERE / "out").glob("*.json")}
    for p in out["provenance"]:
        data = (HERE / "raw" / p["file"]).read_bytes()
        check(hashlib.sha256(data).hexdigest() == p["sha256"], f"checksum {p['file']}")

    fin = out["financials"]
    years = [r["fiscal_year"] for r in fin["rows"]]
    check(years == list(range(years[0], years[-1] + 1)), "fiscal years run without gaps or duplicates")
    check(fin["unit"] == "SEK", "unit is SEK")
    facts = build.load("companyfacts.json")["facts"]["ifrs-full"]
    traced = all(
        any(f["accn"] == r[key]["accn"] and f["val"] == r[key]["sek"] and f["end"] == f"{r['fiscal_year']}-12-31"
            for f in facts[tag]["units"]["SEK"])
        for r in fin["rows"] for key, tag in build.TAGS.items())
    check(traced, "every financial value traces to one companyfacts fact with its accession number")
    check(all(r[k]["bn"] == round(r[k]["sek"] / 1e9, 1) for r in fin["rows"] for k in build.TAGS), "bn is SEK/1e9 to 1 decimal")

    doj = out["doj"]
    check(all(a["amount"] in a["sentence"] and d["url"].startswith("https://www.justice.gov/") for d in doj for a in d["amounts"]),
          "every amount has its sentence and URL")
    md = MD.read_text(encoding="utf-8")
    svgs = "".join(p.read_text(encoding="utf-8") for p in (HERE / "out").glob("plate-*.svg"))
    stated = {a["amount"] for d in doj for a in d["amounts"]}
    used = set(re.findall(r"\$[\d,]*\d", md.split("\n## Sources")[0]))
    check(used <= stated, f"the .md uses only amounts in doj.json (other: {sorted(used - stated)})")

    known = set()
    for row in fin["rows"]:
        for key in build.TAGS:
            known.add(abs(row[key]["bn"]))
    known |= {float(a[1:].replace(",", "")) for a in stated if a[-1].isdigit()}
    import plate_kit
    known |= {v for v in out["filing"].values() if isinstance(v, float)}
    check(out["filing"]["open_matters"] == 4 and out["filing"]["us_resolutions"] == 2, "four open matters and two US resolutions, as the tiles say")
    own = HERE.parent / "ownership-screen" / "out"
    screen = json.loads((own / "summary.json").read_text(encoding="utf-8"))
    check(screen["with_exact"] == 0 and screen["with_review"] == 0, "the screen still finds no match, as the page says")
    tree = json.loads((own / "tree.json").read_text(encoding="utf-8"))
    russian = [c for c in tree if c["country"] == "RU"]
    check(len(russian) == 1 and russian[0]["registration"] == "LAPSED" and russian[0]["name"] in md,
          "one subsidiary is registered in Russia, its registration has lapsed and the page names it as the register does")
    for f in sorted(own.glob("*.json")):
        if f.name != "provenance.json":
            known |= plate_kit.values(json.loads(f.read_text(encoding="utf-8")))
    known.add(80.0)  # the review threshold, written as a percentage
    known |= plate_kit.values(json.loads((HERE.parent / "ericsson-ratios" / "out" / "summary.json").read_text(encoding="utf-8")))
    missing = sorted(prose_numbers(md) - known)
    check(not missing, f"every number in the .md is in out/*.json (missing: {missing})")

    # Names are read from the releases at run time, so none are written into this repository.
    text = " ".join(" ".join(build.plain(r["body"])) for r in build.load("doj-releases.json")["results"])
    titles = r"(?:Attorneys?(?: General)?|Judge|Chief(?! [A-Z]\w+ (?:of|Division))|Berman|Acting Assistant Chief)"
    found = re.findall(titles + r"(?: General)? ((?:[A-Z][a-z]+\.? ){1,3}[A-Z][a-z]{2,})", text)
    surnames = {name.split()[-1] for name in found} - {"Office", "Division", "General", "Section", "District", "Attorney", "York", "Unit"}
    check(len(surnames) >= 5, f"name scan found {len(surnames)} surnames to look for")
    published = md + svgs + "".join((HERE / "out" / f"{n}.json").read_text(encoding="utf-8") for n in ("doj", "financials", "filings"))
    hits = sum(bool(re.search(rf"\b{s}\b", published)) for s in surnames)
    check(hits == 0, f"no personal name from the releases is published (hits: {hits})")

    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
