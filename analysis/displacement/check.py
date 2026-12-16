"""Reviewer checks for the displacement entry. Exit code 0 when all pass. Run after fetch.py and build.py."""
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # python -I leaves the script folder off the path
import build  # noqa: E402

MD = HERE.parents[1] / "src" / "content" / "work" / "sudan-conflict.md"
KEYS = [k for k, _, _ in build.PARTS]
failures = []


def check(ok, label):
    print(("PASS " if ok else "FAIL ") + label)
    if not ok:
        failures.append(label)


def numbers_in(obj):
    if isinstance(obj, (int, float)) and not isinstance(obj, bool):
        return {abs(float(obj))}
    if isinstance(obj, dict):
        obj = list(obj.values())
    if isinstance(obj, list):
        return set().union(*[numbers_in(v) for v in obj]) if obj else set()
    return set()


def prose_numbers(md):
    """Numbers claimed by the page, without signs. Left out: the Sources section, links and HTML tags,
    dates, years, plate numbers, the licence version and file paths."""
    md = md.split("\n## Sources")[0]
    md = re.sub(r"<sup>.*?</sup>|<[^>]+>|\]\([^)]*\)|https?://\S+|analysis/\S+", " ", md)
    md = re.sub(r"\d{4}-\d{2}-\d{2}|\b(?:19|20)\d{2}\b", " ", md)
    md = re.sub(r"(?i)\bplate[- ]\d+|\bplates: \d+|\border: \d+|CC BY (?:3\.0 IGO|4\.0)", " ", md)
    return {float(m.replace(",", "")) for m in re.findall(r"(?<![\w.])\d[\d,]*(?:\.\d+)?(?!\w)", md)}


def main():
    out = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (HERE / "out").glob("*.json")}
    for p in out["provenance"]:
        check(hashlib.sha256((HERE / "raw" / p["file"]).read_bytes()).hexdigest() == p["sha256"], f"checksum {p['file']}")

    years = out["yearly"]
    check(all(y[k] is None or y[k] >= 0 for y in years for k in KEYS), "every component is >= 0 or null")
    check(all(y["total"] == sum(y[k] for k in KEYS if y[k] is not None) for y in years), "totals equal sum of non-null parts")

    hosts = out["hosts"]
    origin = next(i for i in build.load("totals.json") if i["year"] == hosts["year"])
    expected = sum(build.value(origin[k]) or 0 for k in ("refugees", "asylum_seekers"))
    got = sum(r["total"] for r in hosts["rows"])
    check(got == expected == hosts["origin_total"], f"host rows {got:,} equal origin total {expected:,}")

    urls = [p["url"] for p in out["provenance"]]
    check(all("yearTo=2025&" in u or "year=2025&" in u for u in urls)
          and max(y["year"] for y in years) == hosts["year"] == 2025 and not any("idmc" in u for u in urls),
          "only end-year population queries; nothing after 2025; no IDMC endpoint")

    md = MD.read_text(encoding="utf-8").split("<!-- part:displacement -->")[1].split("<!-- /part:displacement -->")[0]
    known = set().union(*[numbers_in(v) for k, v in out.items() if k != "provenance"])
    missing = sorted(prose_numbers(md) - known)
    check(not missing, f"every number in the .md is in out/*.json (missing: {missing})")
    table = re.search(r"<tbody>(.*?)</tbody>", md, re.S).group(1)
    shown = [[int(c.replace(",", "")) for c in re.findall(r"<td>([+\-\d,]+)</td>", row)] for row in table.strip().split("\n")]
    check(shown == [[y["change"][k] for k in ("idps", "refugees", "asylum_seekers", "total")] for y in years if y["change"] and y["year"] >= 2023],
          "change table matches yearly.json for 2023 to 2025, signs included")
    check(not re.search(r"(?i)fled in \d{4}", md), "no stock written as a flow")

    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
