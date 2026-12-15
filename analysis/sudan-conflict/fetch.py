"""Download the UCDP files into raw/ and record where they came from. Run: python -I fetch.py"""
import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
UA = "portfolio-research/1.0 (research use)"
FILES = {
    "ged261-csv.zip": "https://ucdp.uu.se/downloads/ged/ged261-csv.zip",
    "GEDEvent_v26_0_10.csv": "https://ucdp.uu.se/downloads/candidateged/GEDEvent_v26_0_10.csv",
    "GEDEvent_v26_01_26_09.csv": "https://ucdp.uu.se/downloads/candidateged/GEDEvent_v26_01_26_09.csv",
    "ucdp-candidate-codebook.pdf": "https://ucdp.uu.se/downloads/candidateged/ucdp-candidate-codebook1.5.pdf",
    "ged261.pdf": "https://ucdp.uu.se/downloads/ged/ged261.pdf",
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
