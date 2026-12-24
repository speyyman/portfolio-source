"""Download this page's inputs into raw/. Run: python -I fetch.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import plate_kit

FILES = {
    "indicators_afg.csv":
        "https://data.humdata.org/dataset/c05735e7-a799-400f-9608-d2575667d09f/resource/049caf02-9c33-45d9-86cb-e95993804a61/download/indicators_afg.csv",
    "afg_admpop_adm1_2026.csv":
        "https://data.humdata.org/dataset/79484094-6e4a-4fbd-9152-66b42a9b32e0/resource/90ba48e4-648f-4efc-97df-54fe05132e5e/download/afg_admpop_adm1_2026.csv",
}

plate_kit.fetch(HERE, FILES)
