"""Download every 2025 appeal: requirements, funding and caseload. Run: python -I fetch.py"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import plate_kit  # noqa: E402

API = "https://api.hpc.tools"


def main():
    listing = f"{API}/v1/public/plan/year/2025"
    plans = json.loads(plate_kit.download(listing))["data"]
    files = {"plans.json": listing}
    for p in plans:
        files[f"caseload-{p['id']}.json"] = f"{API}/v2/public/plan/{p['id']}?content=entities&disaggregation=false"
        files[f"funding-{p['id']}.json"] = f"{API}/v1/public/fts/flow?planId={p['id']}&groupby=organization&limit=1"
    plate_kit.fetch(HERE, files)


if __name__ == "__main__":
    main()
