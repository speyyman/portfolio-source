# afghanistan-conflict

Part of the page at /work/afghanistan/. Run in this order, with Python's standard library only:

    python -I fetch.py
    python -I build.py
    python -I check.py

raw/ is not committed. out/provenance.json records each input with its address, size and checksum.
UCDP, FTS and other live sources change. A new download may not match the recorded checksum.
The build for afghanistan-counts reads the outputs of afghanistan-conflict and afghanistan-aid.
