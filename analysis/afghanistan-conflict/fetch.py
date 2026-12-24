"""Download this page's inputs into raw/. Run: python -I fetch.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import plate_kit

FILES = {
    "ged261-csv.zip":
        "https://ucdp.uu.se/downloads/ged/ged261-csv.zip",
    "GEDEvent_v25_01_25_09.csv":
        "https://ucdp.uu.se/downloads/candidateged/GEDEvent_v25_01_25_09.csv",
    "GEDEvent_v25_0_10.csv":
        "https://ucdp.uu.se/downloads/candidateged/GEDEvent_v25_0_10.csv",
    "GEDEvent_v25_0_11.csv":
        "https://ucdp.uu.se/downloads/candidateged/GEDEvent_v25_0_11.csv",
    "GEDEvent_v25_0_12.csv":
        "https://ucdp.uu.se/downloads/candidateged/GEDEvent_v25_0_12.csv",
    "GEDEvent_v26_01_26_09.csv":
        "https://ucdp.uu.se/downloads/candidateged/GEDEvent_v26_01_26_09.csv",
    "GEDEvent_v26_0_10.csv":
        "https://ucdp.uu.se/downloads/candidateged/GEDEvent_v26_0_10.csv",
    "GEDEvent_v26_0_11.csv":
        "https://ucdp.uu.se/downloads/candidateged/GEDEvent_v26_0_11.csv",
}

plate_kit.fetch(HERE, FILES)
