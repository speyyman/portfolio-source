Desk review of Ericsson from SEC XBRL data and US Justice Department press releases. Python, standard library only.
1. `python -I fetch.py` downloads into raw/ (not committed) and writes out/provenance.json.
2. `python -I build.py` writes out/*.json and the plates, and copies the plates to public/work/ericsson-due-diligence/.
3. `python -I check.py` runs the checks on the data and on the page.
Note: justice.gov release pages answer scripts with a bot check, so the releases come from the DOJ developer API.
