"""Assertions for the entry. Exit code 0 if all pass. Run: python -I check.py

The name scan prints file names and counts only, never a name.
"""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT, SITE = HERE / "out", HERE.parents[1]
MD = SITE / "src" / "content" / "work" / "sanctions-lag.md"  # the page that now quotes these counts
fails = []


def check(ok, what):
    print(("PASS " if ok else "FAIL ") + what)
    if not ok:
        fails.append(what)


def load(name):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


data = (HERE / "raw" / "SDN.CSV").read_bytes()
try:
    raw = data.decode("utf-8")
except UnicodeDecodeError:
    raw = data.decode("cp1252")
rows = [r for r in csv.reader(raw.splitlines()) if len(r) == 12]
s, types, programs = load("summary.json"), load("types.json"), load("programs.json")
check(sum(t["entries"] for t in types) == s["total_entries"] == len(rows), "type counts add up to the number of rows")
check(sum(r["entries"] for r in programs["top"]) == s["tag_memberships"] >= s["total_entries"], "programme sum >= total")
check(s["tag_memberships"] - s["total_entries"] == s["memberships_minus_entries"], "difference is reported")

names = set()
for r in rows:
    name = " ".join(r[1].split()).lower()
    names.add(name)
    if r[2].strip() == "individual" and ", " in name:  # also the "given family" order
        family, given = name.split(", ", 1)
        names.add(f"{given} {family}")
names = {n for n in names if len(n) >= 8}
files = [p for d in (OUT, SITE / "public" / "work" / "sanctions-list", SITE / "dist" / "work" / "sanctions-list") if d.is_dir() for p in d.rglob("*") if p.is_file()]
files += [MD] + [p for p in HERE.iterdir() if p.is_file()]
for f in sorted(set(files)):
    hay = " ".join(f.read_text(encoding="utf-8").split()).lower()
    hits = sum(n in hay for n in names)
    if hits:
        check(False, f"{f.name}: contains {hits} value(s) from the name column")
check(not [w for w in fails if "name column" in w], f"no listed name in {len(set(files))} output, page and code files")

sys.exit(1 if fails else 0)
