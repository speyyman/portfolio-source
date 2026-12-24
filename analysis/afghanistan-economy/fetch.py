"""Download this page's inputs into raw/. Run: python -I fetch.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import plate_kit

FILES = {
    "indicators_afg.csv":
        "https://data.humdata.org/dataset/c05735e7-a799-400f-9608-d2575667d09f/resource/049caf02-9c33-45d9-86cb-e95993804a61/download/indicators_afg.csv",
    "wfp_food_prices_afg.csv":
        "https://data.humdata.org/dataset/a246cbac-42d5-47b2-ba75-ac66f69e83de/resource/03e6ce5d-03a2-4e60-8d04-afa39c5972f4/download/wfp_food_prices_afg.csv",
    "real-time-currency-prices-for-afghanistan.csv":
        "https://data.humdata.org/dataset/387fd8d1-e137-4a19-969b-571710a51093/resource/c1a7e754-db30-41e2-a0b4-7e8ca071e2c8/download/real-time-currency-prices-for-afghanistan.csv",
    "afg_admpop_adm1_2021_v2.csv":
        "https://data.humdata.org/dataset/79484094-6e4a-4fbd-9152-66b42a9b32e0/resource/ff845676-6d74-418b-910f-1e64788a1d67/download/afg_admpop_adm1_2021_v2.csv",
    "afg_admpop_adm1_2026.csv":
        "https://data.humdata.org/dataset/79484094-6e4a-4fbd-9152-66b42a9b32e0/resource/90ba48e4-648f-4efc-97df-54fe05132e5e/download/afg_admpop_adm1_2026.csv",
    "afg_estimated_population_2027_dwg_202607_admin1.csv":
        "https://data.humdata.org/dataset/b052afcb-bbea-45b7-b279-40fc2d6bd00b/resource/09a2b081-ba21-4a1b-b468-deba64d56e2a/download/afg_estimated_population_2027_dwg_202607_admin1.csv",
}

plate_kit.fetch(HERE, FILES)
