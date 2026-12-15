# Civil liberties, 2015 to 2025
Run in this folder:

1. `python -I fetch.py` downloads V-Dem's data file into raw/ (not committed).
2. `python -I extract_vdem.py` cuts two years and four columns into out/vdem-civlib.csv. Needs `pip install pyreadr pandas`.
3. `python -I build.py` writes out/ and copies the plates to the site. Standard library only.
4. `python -I check.py` exits 0 if the checks pass.

Data: V-Dem v16. V-Dem publishes its dataset under CC BY-SA 4.0, so the plates and derived files carry that licence.
