"""Download this page's inputs into raw/. Run: python -I fetch.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import plate_kit

FILES = {
    "afg_admin_boundaries.geojson.zip":
        "https://data.humdata.org/dataset/4c303d7b-8eae-4a5a-a3aa-b2331fa39d74/resource/dea1c7ff-f965-437c-a847-30aff43fd646/download/afg_admin_boundaries.geojson.zip",
}

plate_kit.fetch(HERE, FILES)
