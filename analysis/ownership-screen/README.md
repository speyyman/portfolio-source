# Sanctions screen

Run `python -I fetch.py`, `python -I build.py`, `python -I check.py`. Standard library only.

Reads organisation entries from the OFAC SDN, UK, UN and EU lists (the EU file comes from `../sanctions-lag/fetch.py`) and the LEI records under Ericsson (GLEIF, CC0).
People, vessels and aircraft are never read. `raw/` is not committed; `out/provenance.json` records each download.
