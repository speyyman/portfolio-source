"""Download Sudan's response plans and their reported funding from OCHA's Financial Tracking Service
into raw/. Run: python -I fetch.py"""
import hashlib
import json
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
UA = "portfolio-research/1.0 (research use)"
API = "https://api.hpc.tools/v1/public"
# The country response plans, one per year. The 2020 pandemic envelopes are separate and left out.
PLANS = {2018: 635, 2019: 670, 2020: 870, 2021: 1014, 2022: 1068, 2023: 1123, 2024: 1188, 2025: 1220, 2026: 1514}
FILES = {"plans.json": f"{API}/plan/country/SDN",
         "country-2025.json": f"{API}/fts/flow?countryISO3=SDN&year=2025&limit=1",
         "sectors-2025.json": f"{API}/fts/flow?planId={PLANS[2025]}&groupby=cluster"}
FILES |= {f"plan-{year}.json": f"{API}/fts/flow?planId={plan}&groupby=organization" for year, plan in PLANS.items()}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in (1, 2):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return r.read()
        except OSError:
            if attempt == 2:
                raise
            time.sleep(3)


def main():
    (HERE / "raw").mkdir(exist_ok=True)
    (HERE / "out").mkdir(exist_ok=True)
    record = []
    for name, url in FILES.items():
        data = get(url)
        (HERE / "raw" / name).write_bytes(data)
        record.append({"file": name, "url": url,
                       "accessed_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                       "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
        print(name, len(data))
    (HERE / "out" / "provenance.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
