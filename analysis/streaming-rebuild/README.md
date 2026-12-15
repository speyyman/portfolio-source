# Streaming backend, small rewrite and cost figures

`links.py` is a small rewrite, made in December 2026 for the site, of the idea behind time-limited download links. It is not the original code. `cost.py` works out the data cost of the two bit rates and writes `out/cost.json`. `check.py` tests the links and checks the page's numbers against `out/cost.json`.

Run `python -I cost.py` then `python -I check.py`.
