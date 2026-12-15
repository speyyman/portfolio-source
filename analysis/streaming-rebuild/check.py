"""Tests for links.py, and a check that the numbers on the page match out/cost.json.
Exit code 0 when all pass. Run: python -I cost.py && python -I check.py"""
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # python -I leaves it off the path
import links  # noqa: E402

SECRET = b"test-only-secret"
link = links.sign(SECRET, "track-1", 128, "user-1", lifetime=60, now=1000)
cases = {
    "a fresh link works": links.verify(SECRET, link, now=1059),
    "it stops at the time limit": not links.verify(SECRET, link, now=1060),
    "the quality cannot be changed": not links.verify(SECRET, link | {"quality": 320}, now=1001),
    "the track cannot be changed": not links.verify(SECRET, link | {"track": "track-2"}, now=1001),
    "the user cannot be changed": not links.verify(SECRET, link | {"user": "user-2"}, now=1001),
    "the limit cannot be moved": not links.verify(SECRET, link | {"expires": 9999}, now=1001),
    "another secret is refused": not links.verify(b"other", link, now=1001),
}

cost = json.loads((HERE / "out" / "cost.json").read_text(encoding="utf-8"))
page = (HERE.parents[1] / "src" / "content" / "work" / "streaming-platform.md").read_text(encoding="utf-8")
for kbps, r in cost["rates"].items():
    want = f"| {kbps} kbps | {r['mb_per_song']} MB | {r['mb_per_hour']} MB | {r['hours_per_gb']} | {r['afn_per_month']} AFN |"
    cases[f"table row {kbps} kbps"] = want in page
q = cost["quoted"]
cases["median mobile speed"] = f"{q['median_mobile_mbps']} Mbps" in page
cases["320 kbps needs 0.32 Mbps"] = f"{cost['rates']['320']['mbps_needed']} Mbps" in page
cases["5 GB plan share"] = f"{q['five_gb_plan_percent_of_income']}%" in page
cases["price of 1 GB"] = f"{cost['assumptions']['afn_per_gb']} afghanis" in page
cases["lower rate share of data"] = f"to {cost['low_rate_share_of_data_percent']}%" in page
cases["the page code is links.py"] = all(
    part in page for part in ("def sign(secret, track, quality, user, lifetime=900, now=None):", "def verify(secret, link, now=None):", "def _signature(secret, track, quality, user, expires):"))
cases["old anchors s1 to s8 exist"] = all(f'id="s{i}"' in page for i in range(1, 9))
for label, ok in cases.items():
    print(("PASS " if ok else "FAIL ") + label)
sys.exit(0 if all(cases.values()) else 1)
