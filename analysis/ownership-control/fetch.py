"""Take the LEI codes the US list itself gives for organisations, and fetch those register records.
Run ../sanctions-lag/fetch.py first, then: python -I fetch.py"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import plate_kit  # noqa: E402

SOURCE = HERE.parent / "sanctions-lag" / "raw" / "us.xml"
API = "https://api.gleif.org/api/v1/lei-records?page%5Bsize%5D=200&filter%5Blei%5D="


def listed_leis():
    """{LEI: US entry id} for organisations. Nothing about people is read."""
    out = {}
    for _, el in ET.iterparse(SOURCE, events=("end",)):
        if el.tag.split("}")[-1] != "entity":
            continue
        ns = el.tag[: -len("entity")]
        if el.findtext(f"{ns}generalInfo/{ns}entityType") == "Entity":
            for doc in el.iter(f"{ns}identityDocument"):
                number = (doc.findtext(f"{ns}documentNumber") or "").strip()
                if doc.findtext(f"{ns}type") == "Legal Entity Number" and re.fullmatch(r"[0-9A-Z]{18}\d\d", number):
                    out[number] = el.get("id")
        el.clear()
    return out


def main():
    codes = sorted(listed_leis())
    plate_kit.fetch(HERE, {f"gleif-{i // 100}.json": API + ",".join(codes[i:i + 100]) for i in range(0, len(codes), 100)})


if __name__ == "__main__":
    main()
