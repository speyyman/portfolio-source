"""Shared parts of the newer analyses: download with a record, write the charts, check the page.

Each analysis folder holds fetch.py, build.py and check.py. `here` is that folder; its name is the page's."""
import hashlib
import json
import re
import shutil
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

import plate_theme

SITE = Path(__file__).resolve().parents[1]
UA = "portfolio-research/1.0 (research use)"
TEXT, TEXT2, RULE, RULE_STRONG, BAND = "#ECEEEC", "#C0C5C4", "#2F3334", "#4E5354", "#232627"
RECORD, METHOD, IMAGE, NEUTRAL = "#F5B52E", "#7FB2E5", "#F07C90", "#7F8789"


# ---- download

def download(url, headers=None, timeout=300):
    req = urllib.request.Request(url, headers={"User-Agent": UA, **(headers or {})})
    for attempt in (1, 2, 3):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except OSError:
            if attempt == 3:
                raise
            time.sleep(3 * attempt)


def fetch(here, files, headers=None):
    """files: {name: url}. Writes raw/name and out/provenance.json."""
    raw, out = here / "raw", here / "out"
    raw.mkdir(exist_ok=True)
    out.mkdir(exist_ok=True)
    record = []
    for name, url in files.items():
        data = download(url, headers)
        (raw / name).write_bytes(data)
        record.append({"file": name, "url": url, "accessed_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                       "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
        print(name, len(data))
    write_json(here, "provenance.json", record)


def write_json(here, name, obj):
    (here / "out").mkdir(exist_ok=True)
    (here / "out" / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


# ---- charts

def text(x, y, s, fill=TEXT2, anchor="start", size=13):
    return f'<text x="{x:.1f}" y="{y:.1f}" fill="{fill}" text-anchor="{anchor}" font-size="{size}">{escape(str(s))}</text>'


def line(x1, y1, x2, y2, stroke=RULE_STRONG, width=1):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{width}"/>'


def rect(x, y, w, h, fill, opacity=None):
    op = f' fill-opacity="{opacity:.2f}"' if opacity is not None else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"{op}/>'


def dot(x, y, r, fill):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}"/>'


def svg(here, name, w, h, title, desc, body, page=None):
    """Write out/name, themed for light and dark, and copy it to public/work/<page>/."""
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h:.0f}" width="{w}" height="{h:.0f}" role="img" '
         f'font-family="Host Grotesk, system-ui, sans-serif" font-size="13" fill="{TEXT2}">\n'
         f"<title>{escape(title)}</title>\n<desc>{escape(desc)}</desc>\n" + "\n".join(body) + "\n</svg>\n")
    (here / "out").mkdir(exist_ok=True)
    (here / "out" / name).write_text(plate_theme.apply(s), encoding="utf-8", newline="\n")
    public = SITE / "public" / "work" / (page or here.name)
    public.mkdir(parents=True, exist_ok=True)
    shutil.copy2(here / "out" / name, public / name)


# ---- checks

def numbers(s):
    return {float(m.replace(",", "")) for m in re.findall(r"(?<![\w.])\d(?:[\d,]*\d)?(?:\.\d+)?(?![\w])", s)}


def prose_numbers(md):
    """Numbers claimed by a page. Left out: Sources, links, tags, dates, years, form and plate numbers, licences."""
    md = md.split("\n## Sources")[0]
    md = re.sub(r"(?m)^(order|plates): .*$", " ", md)
    md = re.sub(r"<sup>.*?</sup>|<[^>]+>|\]\([^)]*\)|https?://\S+|analysis/\S+|`[^`]*`", " ", md)
    months = "January|February|March|April|May|June|July|August|September|October|November|December"
    md = re.sub(rf"\b\d{{1,2}} (?:{months})\b|\d{{4}}-\d{{2}}-\d{{2}}|\b(?:19|20)\d{{2}}\b", " ", md)
    md = re.sub(r"(?i)\b(?:plate|figure)[- ]\d+|CC BY(?: |-)\d\.\d(?: IGO)?|\b20-F(?:/A)?|\b9303\b", " ", md)
    return numbers(md)


def values(obj):
    """Every number inside the output files, as written and as absolute values."""
    if isinstance(obj, dict):
        return set().union(set(), *(values(v) | numbers(str(k)) for k, v in obj.items()))
    if isinstance(obj, list):
        return set().union(set(), *map(values, obj))
    if isinstance(obj, bool) or obj is None:
        return set()
    if isinstance(obj, (int, float)):
        return {float(abs(obj))}
    return numbers(obj)


def part(md_path, name):
    """The text of one marked part of a merged page."""
    text = md_path.read_text(encoding="utf-8")
    return text.split(f"<!-- part:{name} -->")[1].split(f"<!-- /part:{name} -->")[0]


class Checks:
    def __init__(self, here):
        self.here, self.failed = here, 0
        self.out = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (here / "out").glob("*.json")}

    def __call__(self, ok, label):
        print(("PASS " if ok else "FAIL ") + label)
        self.failed += not ok

    def checksums(self):
        for p in self.out["provenance"]:
            path = self.here / "raw" / p["file"]
            if path.exists():
                self(hashlib.sha256(path.read_bytes()).hexdigest() == p["sha256"], f"checksum {p['file']}")

    def page(self, md_path, extra=(), also=(), only=None):
        """also: names of sibling analysis folders whose outputs this page may quote (for merged pages)."""
        md = part(md_path, only) if only else md_path.read_text(encoding="utf-8")
        known = values([v for k, v in self.out.items() if k != "provenance"]) | {float(x) for x in extra}
        folders = [self.here / "out"]
        for name in also:
            folder = self.here.parent / name / "out"
            folders.append(folder)
            for f in sorted(folder.glob("*.json")):
                if f.name != "provenance.json":
                    known |= values([json.loads(f.read_text(encoding="utf-8"))])
        missing = sorted(prose_numbers(md) - known)
        self(not missing, f"every number in {md_path.name} comes from the outputs (missing: {missing})")
        for name in re.findall(r'src="/work/[\w-]+/([\w.-]+\.svg)"', md):
            found = next((f / name for f in folders if (f / name).exists()), None)
            body = found.read_text(encoding="utf-8") if found else ""
            outside = re.sub(r"<style>.*?</style>", "", body)
            self(bool(body) and not re.search(r'(fill|stroke)="#', outside), f"{name} exists and follows the theme")

    def done(self):
        raise SystemExit(1 if self.failed else 0)
