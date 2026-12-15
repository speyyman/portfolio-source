# Displacement from Sudan (UNHCR Refugee Population Statistics Database, CC BY 3.0 IGO as labelled on HDX)
Run with Python 3.15, standard library only, from this folder.
`python -I fetch.py` saves API responses to raw/ (not committed) and records URL, time, bytes, sha256 in out/provenance.json.
`python -I build.py` writes out/ and copies the SVGs to public/; `python -I check.py` runs the reviewer checks.
Licence as labelled on https://data.humdata.org/dataset/unhcr-population-data-for-sdn (the unhcr.org terms page could not be read).
