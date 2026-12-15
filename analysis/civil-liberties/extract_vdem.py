"""Cut the two years and four columns this entry needs out of V-Dem's own R data file.
This is the only step that needs more than the standard library:  pip install pyreadr pandas
Run: python -I extract_vdem.py [folder holding those packages]"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if len(sys.argv) > 1:
    sys.path.append(sys.argv[1])
import pyreadr  # noqa: E402

COLUMNS = ["country_name", "country_text_id", "year", "v2x_civlib", "v2x_civlib_codelow", "v2x_civlib_codehigh"]


def main():
    table = pyreadr.read_r(str(HERE / "raw" / "vdem.RData"))["vdem"]
    cut = table[table["year"].isin([2015, 2025])][COLUMNS].dropna()
    cut = cut.sort_values(["country_text_id", "year"]).astype({"year": int})
    (HERE / "out").mkdir(exist_ok=True)
    cut.to_csv(HERE / "out" / "vdem-civlib.csv", index=False, float_format="%.3f", lineterminator="\n", encoding="utf-8")
    print(len(cut), "rows")


if __name__ == "__main__":
    main()
