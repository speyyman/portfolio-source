# OFAC SDN list in totals
Python 3, standard library only. Run in this folder:
`python -I fetch.py` (downloads into raw/, which is not committed), then `python -I build.py` (writes totals to out/ and copies plates to the site),
then `python -I check.py` (exit code 0 if the checks pass; it needs raw/ to scan the outputs for listed names).
Only counts are published. Not a screening tool. The list changes often, so a new run gives new numbers.
