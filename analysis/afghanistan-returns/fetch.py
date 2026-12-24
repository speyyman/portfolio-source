"""Download this page's inputs into raw/. Run: python -I fetch.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import plate_kit

FILES = {
    "afghan-refugee-returnee-2025.csv":
        "https://data.humdata.org/dataset/d744d00e-9c8c-4207-b377-9f270ee0919b/resource/9a9c3bd7-9171-461e-a667-fc266bf35e78/download/afghan-refugee-returnee-2025.csv",
    "afghan-refugee-returnee-2026.csv":
        "https://data.humdata.org/dataset/5a2f5a07-3066-4149-a537-b683a5ff5c20/resource/741d94b4-7a48-468d-a25e-65bc4e2b2cee/download/afghan-refugee-returnee-2026.csv",
    "unhcr_returns_monthly.json":
        "https://data.unhcr.org/population/?widget_id=706377&sv_id=32&population_group=5717,5718,5720",
    "solutions_originating_afg.csv":
        "https://data.humdata.org/dataset/95d6d9db-40b4-4d94-9d61-4d90cb114740/resource/eca76978-a76c-468c-96cb-9bebf77d8eac/download/solutions_originating_afg.csv",
}

plate_kit.fetch(HERE, FILES)
