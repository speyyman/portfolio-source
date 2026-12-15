"""Download the source files into raw/ and record where they came from. Run: python -I fetch.py"""
import hashlib
import json
import os
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
# The SEC asks for a name and a contact address here. Set RESEARCH_UA="Name contact@example.org".
UA = os.environ.get("RESEARCH_UA", "portfolio-research/1.0 (research use)")
FILES = {
    "companyfacts.json": "https://data.sec.gov/api/xbrl/companyfacts/CIK0000717826.json",
    "submissions.json": "https://data.sec.gov/submissions/CIK0000717826.json",
    "doj-releases.json": "https://www.justice.gov/api/v1/press_releases.json?pagesize=50&parameters%5Btitle%5D=Ericsson",
    "doj-legalpolicies.html": "https://www.justice.gov/legalpolicies",
    "20f-2025-exhibit.htm": "https://www.sec.gov/Archives/edgar/data/717826/000119312526104149/d948057dex151.htm",
}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in (1, 2):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except OSError:
            if attempt == 2:
                raise


def main():
    raw, out = HERE / "raw", HERE / "out"
    raw.mkdir(exist_ok=True)
    out.mkdir(exist_ok=True)
    record = []
    for name, url in FILES.items():
        data = get(url)
        (raw / name).write_bytes(data)
        record.append({
            "file": name,
            "url": url,
            "accessed_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        })
        print(name, len(data))
    (out / "provenance.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
