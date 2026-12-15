"""Download every reported flow to Sudan's 2025 plan. Run: python -I fetch.py"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import plate_kit  # noqa: E402

URL = "https://api.hpc.tools/v1/public/fts/flow?planId=1220&limit=1000"


def main():
    first = json.loads(plate_kit.download(URL))["meta"]
    pages = -(-first["count"] // 1000)
    plate_kit.fetch(HERE, {f"flows-{p}.json": f"{URL}&page={p}" for p in range(1, pages + 1)})


if __name__ == "__main__":
    main()
