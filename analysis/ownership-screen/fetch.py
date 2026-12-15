"""Download the US, UK and UN sanctions lists and Ericsson's LEI tree into raw/. Run: python -I fetch.py"""
import hashlib
import json
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
UA = "portfolio-research/1.0 (research use)"
LEI = "549300W9JLPW15XIFM52"  # Telefonaktiebolaget LM Ericsson
GLEIF = f"https://api.gleif.org/api/v1/lei-records/{LEI}"
FILES = {
    "SDN.CSV": "https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN.CSV",
    "ALT.CSV": "https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ALT.CSV",
    "uk.xml": "https://sanctionslist.fcdo.gov.uk/docs/UK-Sanctions-List.xml",
    "un.xml": "https://scsanctions.un.org/resources/xml/en/consolidated.xml",
    "gleif-parent.json": GLEIF,
    "gleif-direct.json": GLEIF + "/direct-children?page%5Bsize%5D=200",
    "gleif-ultimate.json": GLEIF + "/ultimate-children?page%5Bsize%5D=200",
}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in (1, 2):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2)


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
