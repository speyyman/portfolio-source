"""Fetch GLEIF relationship records (Level 2) for the LEI codes the US list gives. Run: python -I fetch.py

Reads the US list from ../sanctions-lag/raw/us.xml, which must already be on disk. It does not download
that file. The only network use is the GLEIF API (https://api.gleif.org/docs). The endpoint paths below are
the ones in GLEIF's own API documentation and example record:
  /lei-records/<LEI>/direct-parent-relationship
  /lei-records/<LEI>/ultimate-parent-relationship
  /lei-records/<LEI>/direct-child-relationships
GLEIF limits requests to 60 a minute, so the script waits between calls. It asks only for the relationship
records that the LEI record itself links to, so a missing parent does not cost a failed call."""
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import plate_kit  # noqa: E402

API = "https://api.gleif.org/api/v1/lei-records"
RECORDS = API + "?page%5Bsize%5D=200&filter%5Blei%5D="
KINDS = {"direct-parent": "direct-parent-relationship", "ultimate-parent": "ultimate-parent-relationship",
         "direct-children": "direct-child-relationships"}
PAUSE = 1.6  # seconds between calls
REUSE = HERE.parent / "ownership-control" / "raw"


def level_one_records():
    """The LEI records for the listed LEIs. Reuses the copies in ../ownership-control/raw when present."""
    files = sorted(REUSE.glob("gleif-*.json"))
    if files:
        return [(f, json.loads(f.read_text(encoding="utf-8"))["data"]) for f in files]
    import graph
    codes = sorted(graph.listed_leis())
    raw = HERE / "raw"
    raw.mkdir(exist_ok=True)
    out = []
    for i in range(0, len(codes), 100):
        data = plate_kit.download(RECORDS + ",".join(codes[i:i + 100]))
        f = raw / f"gleif-records-{i // 100}.json"
        f.write_bytes(data)
        out.append((f, json.loads(data)["data"]))
        time.sleep(PAUSE)
    return out


def wanted(records):
    """{file name: URL} for each relationship record a LEI record links to."""
    out = {}
    for _, recs in records:
        for r in recs:
            lei = r["id"]
            for key, path in KINDS.items():
                links = r.get("relationships", {}).get(key, {}).get("links", {})
                if "relationship-record" in links or "relationship-records" in links:
                    out[f"rel-{lei}-{key}.json"] = f"{API}/{lei}/{path}" + ("?page%5Bsize%5D=200" if key == "direct-children" else "")
    return out


def main():
    records = level_one_records()
    todo = wanted(records)
    raw, log = HERE / "raw", []
    raw.mkdir(exist_ok=True)
    earlier = {}
    if (REUSE.parent / "out" / "provenance.json").exists():
        earlier = {r["file"]: r for r in json.loads((REUSE.parent / "out" / "provenance.json").read_text(encoding="utf-8"))}
    for f, _ in records:
        data = f.read_bytes()
        log.append({"file": f.name, "url": earlier.get(f.name, {}).get("url", RECORDS + "<listed LEIs>"),
                    "accessed_utc": earlier.get(f.name, {}).get("accessed_utc"),
                    "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
                    "note": "LEI records reused from " + ("../ownership-control/raw" if f.parent == REUSE else "this fetch")})
    for name, url in todo.items():
        data = plate_kit.download(url)
        (raw / name).write_bytes(data)
        log.append({"file": name, "url": url, "accessed_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
        print(name, len(data))
        time.sleep(PAUSE)
    plate_kit.write_json(HERE, "provenance.json", log)
    print(len(todo), "relationship files")


if __name__ == "__main__":
    main()
