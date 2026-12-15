# Who lists first: Russian organisations on the US, UK and EU lists

    python -I fetch.py && python -I build.py && python -I check.py

Organisations only. Matched by the ten-digit Russian tax number (INN) with a valid check digit, using each
list's earliest date on or after 24 February 2022. EU entries with no designation date are left out.

Sources: OFAC SDN list (US government work), UK Sanctions List (OGL v3.0), EU consolidated list
(reuse allowed with acknowledgement, Commission Decision 2011/833/EU).
