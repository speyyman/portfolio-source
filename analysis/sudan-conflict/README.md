# Sudan conflict data (UCDP GED 26.1 and Candidate Events)
Run with Python 3.15, standard library only, from this folder:
`python -I fetch.py` downloads to raw/ (not committed) and records URL, time, bytes, sha256 in out/provenance.json.
`python -I build.py` writes out/ and copies the SVGs to public/; `python -I check.py` runs the reviewer checks.
Data: UCDP, CC BY 4.0, https://ucdp.uu.se/downloads/
`python -I fetch_basemap.py` downloads one Natural Earth file (Admin 0 countries, 1:50m, public domain) for the outline on plate 4, and adds its record to out/provenance.json. Terms: https://www.naturalearthdata.com/about/terms-of-use/
