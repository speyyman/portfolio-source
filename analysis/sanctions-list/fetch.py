"""Download the inputs into raw/ and record provenance in out/provenance.json. Run: python -I fetch.py"""
import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = {
    "SDN.CSV": "https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN.CSV",
    "DAT_SPEC.TXT": "https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/DAT_SPEC.TXT",
    "program-tags.html": "https://ofac.treasury.gov/specially-designated-nationals-list-sdn-list/program-tag-definitions-for-ofac-sanctions-lists",
}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "portfolio-research/1.0 (research use)"})
    for attempt in (1, 2):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except OSError:
            if attempt == 2:
                raise


(HERE / "raw").mkdir(exist_ok=True)
(HERE / "out").mkdir(exist_ok=True)
prov = []
for name, url in FILES.items():
    data = get(url)
    (HERE / "raw" / name).write_bytes(data)
    prov.append({"file": name, "url": url, "accessed_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                 "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
    print(name, len(data))
(HERE / "out" / "provenance.json").write_text(json.dumps(prov, indent=1) + "\n", encoding="utf-8", newline="\n")
