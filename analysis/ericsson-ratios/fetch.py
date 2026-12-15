"""Download both companies' XBRL facts from the SEC. Run: python -I fetch.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import plate_kit  # noqa: E402

FILES = {
    "ericsson.json": "https://data.sec.gov/api/xbrl/companyfacts/CIK0000717826.json",
    "nokia.json": "https://data.sec.gov/api/xbrl/companyfacts/CIK0000924613.json",
}

if __name__ == "__main__":
    plate_kit.fetch(HERE, FILES)
