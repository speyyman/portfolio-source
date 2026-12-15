"""Download asylum decisions for people from Sudan and Afghanistan. Run: python -I fetch.py"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import plate_kit  # noqa: E402

# cf_type=ISO makes "coo" a three-letter ISO code (UNHCR's own code for Sudan differs).
URL = ("https://api.unhcr.org/population/v1/asylum-decisions/"
       "?limit=1000&page={page}&yearFrom=2015&yearTo=2025&coo={coo}&coa_all=true&cf_type=ISO")


def main():
    files = {}
    for coo in ("SDN", "AFG"):
        pages = json.loads(plate_kit.download(URL.format(page=1, coo=coo)))["maxPages"]
        files.update({f"{coo}-{p}.json": URL.format(page=p, coo=coo) for p in range(1, pages + 1)})
    plate_kit.fetch(HERE, files)


if __name__ == "__main__":
    main()
