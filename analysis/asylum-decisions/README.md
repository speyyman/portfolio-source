# Asylum decisions for people from Sudan and Afghanistan

    python -I fetch.py && python -I build.py && python -I check.py

- Source: UNHCR Refugee Population Statistics Database, asylum decisions API. CC BY 4.0.
- First-instance decisions counted in persons.
- Protection rate: (refugee status + other protection) / (those two + rejected). Closed cases are left out.
- A host country is shown when it decided at least 1,000 cases from that origin in the year.
