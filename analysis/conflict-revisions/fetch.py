"""Download UCDP's preliminary 2025 files and the final yearly dataset. Run: python -I fetch.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import plate_kit  # noqa: E402

BASE = "https://ucdp.uu.se/downloads/"
CANDIDATE = ["GEDEvent_v25_01_25_09.csv", "GEDEvent_v25_0_10.csv", "GEDEvent_v25_0_11.csv", "GEDEvent_v25_0_12.csv"]
FILES = {name: BASE + "candidateged/" + name for name in CANDIDATE} | {"ged261-csv.zip": BASE + "ged/ged261-csv.zip"}

if __name__ == "__main__":
    plate_kit.fetch(HERE, FILES)
