"""Download one Natural Earth boundary file (public domain) into raw/ and add its record to out/provenance.json.

Terms of use: https://www.naturalearthdata.com/about/terms-of-use/ ("in the public domain", no permission needed).
It does not touch the UCDP entries already in provenance.json. Run once: python -I fetch_basemap.py"""
import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
UA = "portfolio-research/1.0 (research use)"
NAME = "ne_50m_admin_0_countries.geojson"
URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/" + NAME
TERMS = "https://www.naturalearthdata.com/about/terms-of-use/"


def main():
    raw, out = HERE / "raw", HERE / "out"
    raw.mkdir(exist_ok=True)
    req = urllib.request.Request(URL, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = r.read()
    (raw / NAME).write_bytes(data)
    path = out / "provenance.json"
    record = [p for p in json.loads(path.read_text(encoding="utf-8")) if p["file"] != NAME]
    record.append({
        "file": NAME,
        "url": URL,
        "licence": "Public domain (Natural Earth)",
        "terms": TERMS,
        "accessed_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    })
    path.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(NAME, len(data))


if __name__ == "__main__":
    main()
