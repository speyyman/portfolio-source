"""Data cost of streaming audio at the two bit rates, from the rates and the January 2025 price of data.
Writes out/cost.json. Run: python -I cost.py"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

RATES_KBPS = (128, 320)
SONG_SECONDS = 4 * 60
LISTENING_HOURS_PER_DAY = 1
DAYS = 30
AFN_PER_GB = 95        # price set by the authorities in January 2025 (Amu TV, 2 January 2025)
MB_PER_GB = 1000
MEDIAN_MOBILE_MBPS = 8.13   # DataReportal, Digital 2025: Afghanistan (Ookla speeds)
FIVE_GB_PLAN_PERCENT_OF_INCOME = 18.3  # ITU DataHub

rows = {}
for kbps in RATES_KBPS:
    mb_per_hour = kbps * 3600 / 8 / 1000
    month_mb = mb_per_hour * LISTENING_HOURS_PER_DAY * DAYS
    rows[str(kbps)] = {
        "mb_per_song": round(kbps * SONG_SECONDS / 8 / 1000, 1),
        "mb_per_hour": round(mb_per_hour),
        "hours_per_gb": round(MB_PER_GB / mb_per_hour),
        "afn_per_month": round(month_mb / MB_PER_GB * AFN_PER_GB),
        "mbps_needed": round(kbps / 1000, 2),
    }

out = {
    "assumptions": {"song_seconds": SONG_SECONDS, "hours_per_day": LISTENING_HOURS_PER_DAY, "days": DAYS,
                    "afn_per_gb": AFN_PER_GB, "mb_per_gb": MB_PER_GB},
    "quoted": {"median_mobile_mbps": MEDIAN_MOBILE_MBPS, "five_gb_plan_percent_of_income": FIVE_GB_PLAN_PERCENT_OF_INCOME},
    "rates": rows,
    "low_rate_share_of_data_percent": round(100 * RATES_KBPS[0] / RATES_KBPS[1]),
}
(HERE / "out").mkdir(exist_ok=True)
(HERE / "out" / "cost.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
print(json.dumps(out["rates"], indent=2))
