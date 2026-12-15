"""Save UNHCR population API responses verbatim in raw/ and record them. Run: python -I fetch.py"""
import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
UA = "portfolio-research/1.0 (research use)"
API = "https://api.unhcr.org/population/v1/population/"
# Without cf_type=ISO, coo=SDN returns an empty list (UNHCR's own code for Sudan is SUD).
END_YEAR = 2025  # latest end-year; 2026 rows are mid-year statistics and are not used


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

    def save(name, url):
        data = get(url)
        (raw / name).write_bytes(data)
        record.append({"file": name, "url": url,
                       "accessed_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                       "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
        print(name, len(data))
        return json.loads(data)

    save("totals.json", f"{API}?limit=100&yearFrom=2015&yearTo={END_YEAR}&coo=SDN&cf_type=ISO")
    page, pages = 1, 1
    while page <= pages:
        url = f"{API}?limit=1000&page={page}&year={END_YEAR}&coo=SDN&coa_all=true&cf_type=ISO"
        pages = save(f"hosts-{page}.json", url)["maxPages"]
        page += 1
    (out / "provenance.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
