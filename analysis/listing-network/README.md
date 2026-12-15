# listing-network

Graph of the organisations on the US sanctions list, built from files already on disk, plus GLEIF
parent-company records. Standard library only. Run everything with `python -I`.

This folder holds the graph, the evaluation behind the page "Sanctions lists as a network" and the review
tool `review.py`. The numbers on the page come from `out/summary.json`, `out/final.json`, `out/dev.json`,
`out/protocol.json` and `out/ranked.json`.

## The review tool

`review.py` ranks US-listed organisations at a date you choose.
It lists the ones the UK or the EU had not listed yet at that date.
Each row shows the score and the graph features behind it.
It needs only Python. It reads `out/edges.json` by default.

```
python -I review.py --from us --to uk --cutoff 2025-07-01 --k 20
```

Only two pairs work: `--from us --to uk` and `--from us --to eu`.
The graph file holds US-listed organisations and no UK or EU entries or links.
So the other four directions are refused with a message and nothing is run.
There is no option for the combined UK or EU label.

Every output starts with the backtest for the pair, read from `out/final.json`.
If the model did not beat the best simple rule for that pair, the list is ordered by that rule and one line says so.
For `us-uk` that is the rule `recency`, so the score and feature columns are empty.

Add `--format html --out review.html` for a file you can open in a browser.
Add `--explain <OFAC ID>` to see one row in full.
Add `--edges <file>`, `--model <file>` or `--final <file>` to read other files than the committed ones.

The tool reads organisations only. It writes IDs and numbers, never names.
A high score is not a finding about any organisation.
It means the organisation's links look like those of companies listed later,
and the backtest says how often that has been true.

Run the tests with `python -I -m unittest discover -s tests` from this folder.

## Format of `out/edges.json` (read this first)

The file is one JSON object. It holds list IDs, tax numbers, LEIs, dates, programme codes, countries and edge
types. It holds no names and no street addresses. People, vessels and aircraft are never loaded: only OFAC
records whose entity type is `Entity` become nodes.

```
{
 "format": 1,
 "nodes":     [ Node, ... ],
 "addresses": [ {"key": "addr:<16 hex>", "country": "<country text>"} , ... ],
 "edges":     [ Edge, ... ],
 "summary":   { counts }
}
```

### Node

Two kinds, told apart by `key`:

| field | listed organisation (`key` = `ofac:<id>`) | GLEIF-only parent or child (`key` = `lei:<LEI>`) |
|---|---|---|
| `key` | `ofac:6824` | `lei:2138004OMEVX71IU7E09` |
| `ofac_id` | OFAC entity id, a string | `null` |
| `inn` | list of valid 10-digit Russian tax numbers read from tax documents issued in Russia, `[]` if none | `[]` |
| `lei` | the LEI the US list gives, or `null` | the LEI |
| `country` | country of the first address, or `null` | `null` |
| `us_date` | first US `datePublished`, `YYYY-MM-DD` (the OFAC action date) | `null` |
| `uk_date` | earliest UK designation date of any record sharing an `inn`, or `null` | `null` |
| `eu_date` | earliest EU designation date of any record sharing an `inn`, or `null` | `null` |
| `programmes` | list of OFAC programme codes, for example `RUSSIA-EO14024` | `[]` |
| `listed_us` | `true` | `false` |

`uk_date` and `eu_date` are computed with the same rule as `../sanctions-lag/build.py` (`by_inn` over dated
entries, earliest date). They are not limited to 2022 onwards. `us_date` follows `read_us` (earliest
`datePublished`). Listed organisations with no `datePublished` get `us_date: null` and never count at any
cutoff.

Not exported: names, normalised names, address text, city, UK and EU record IDs. A loader that needs
`name_norm` must read it locally from `../sanctions-lag/raw/us.xml`.

A GLEIF-only node exists only when a GLEIF relationship record points at an LEI that no listed organisation
carries. If a listed organisation carries that LEI, the edge points at its `ofac:` node instead.

### Edge

`{"type", "src", "dst", ...}` where `src` and `dst` are node keys (or an address key for `AT`).

| `type` | from to | extra fields | source |
|---|---|---|---|
| `OWNED_BY` | organisation `src` is owned or controlled by `dst` | none | OFAC "Owned or Controlled By" |
| `SUPPORTS` | `src` provides support to `dst` | none | OFAC "Providing support to" |
| `ACTS_FOR` | `src` acts for or on behalf of `dst` | none | OFAC "Acting for or on behalf of" |
| `LINKED` | `src` to `dst` | `ofac_type`: `"Owns, controls, or operates"` or `"Associate Of"` | OFAC |
| `CONSOLIDATED_BY` | `src` is consolidated by `dst` (child to parent) | `kind`: `"direct"` or `"ultimate"` | GLEIF Level 2 |
| `AT` | listed organisation `src` to address key `dst` | none | OFAC address with a street line |

OFAC links have no date in the file. GLEIF links are as of the download day, not as of any cutoff. Duplicate
`(type, src, dst)` rows are removed. Links to or from a person, vessel or aircraft are dropped.

Edge field `source` is not stored. It is implied: `CONSOLIDATED_BY` is GLEIF, the others are OFAC.

### Address key

`addr:` plus the first 16 hex characters of SHA-256 over the normalised string
`street lines | city | state | postal code | country`, joined with `|`, each part casefolded, accents
removed, punctuation turned into single spaces. Only addresses with a street line count. Several
translations (scripts) of one OFAC address give several keys.

### Rule for a given cutoff `c` (a `YYYY-MM-DD` string)

* A listed organisation is **present at c** if `us_date` is not null and `us_date < c`.
* An OFAC link or `AT` edge counts at c only if both ends are present at c.
* A GLEIF edge counts at c if every end that is a listed organisation is present at c. A GLEIF-only node is
  present at every cutoff. This is a small, stated leak, because GLEIF data is current.
* **Seeds** at c: organisations present at c whose `uk_date` or `eu_date` is before c.
* **Candidates** at c: present at c, `us_date >= 2022-02-24`, at least one `inn`, no `uk_date` and no `eu_date`
  before c.
* The organisation graph used for degree, PageRank, Adamic-Adar and components is **undirected**, built from
  `OWNED_BY`, `SUPPORTS`, `ACTS_FOR`, `LINKED` and `CONSOLIDATED_BY`, with parallel edges collapsed. Address
  nodes are not part of it. Address sharing is a separate flag.

### Feature table returned by `features.at_cutoff(c)`

`{"cutoff", "seeds": [...], "candidates": [...], "features": {ofac_id: {...}}, "counts": {...}}`.
Feature names: `days_since_us`, `n_programmes`, `batch_mate`, `has_lei`, `action_size`, `degree`,
`seed_nbrs_1`, `seed_nbrs_2`, `ppr`, `adamic_adar`, `addr_shares_seed`, `addr_shares_any`, `gleif_seed`,
`wcc_has_seed`, `wcc_size`. Definitions are in the docstrings of `features.py`. Personalised PageRank is the
unnormalised form `r = (1 - d) * s + d * P r` with `d = 0.85`, `s` uniform over seeds that have at least one
link at c, no redistribution of dangling mass, 100 iterations at most, stop when the L1 change is below 1e-10.
Adamic-Adar sums `1 / ln(degree(n))` over common neighbours `n` of a candidate and each seed.

## Files in this stage

| file | what it does |
|---|---|
| `fetch.py` | Reads the LEI records already in `../ownership-control/raw` (or fetches them in two calls if absent) and fetches the GLEIF relationship records those records link to: 46 calls in this run, 1.6 seconds apart (GLEIF allows 60 a minute). Endpoint paths come from GLEIF's API documentation (`api.gleif.org/docs`) and its example record: `/lei-records/<LEI>/direct-parent-relationship`, `.../ultimate-parent-relationship`, `.../direct-child-relationships`. Writes `raw/rel-*.json` and `out/provenance.json`. It never touches the US, UK or EU downloads. |
| `graph.py` | Reads `../sanctions-lag/raw/us.xml` (organisations only), imports `valid_inn`, `inns`, `read_uk`, `read_eu`, `by_inn` from `../sanctions-lag/build.py` by path, adds the GLEIF records and writes `out/edges.json`. Addresses held by only one organisation are left out, since they can never be shared. |
| `features.py` | `at_cutoff(cutoff)` and the helpers it uses. Reads only `out/edges.json`. |

Run order: `python -I fetch.py`, `python -I graph.py`, then for example
`python -I -c "import sys; sys.path.insert(0,'.'); import features; print(features.at_cutoff('2024-01-01')['counts'])"`.

## Notes for the Neo4j backend

* Node, edge and address fields are exactly as in the format section above. `AT` edges only exist for
  addresses held by two or more organisations.
* Parity targets for `features.py`: `degree`, `seed_nbrs_1`, `seed_nbrs_2`, `adamic_adar`, `wcc_size`,
  `wcc_has_seed`, `ppr`. The organisation graph excludes address nodes. Adamic-Adar uses neighbours inside
  the organisation graph only. PageRank uses 100 iterations and tolerance 1e-10 as caps, damping 0.85, and no
  redistribution of dangling mass. After 100 iterations the change is still above 1e-10 on these graphs, so
  the backend must use the same iteration count to agree to 1e-6.
* Candidate counts differ slightly from a count by tax number, because one organisation can carry two numbers.

## Known limits

* OFAC links have no date in the file. The cutoff rule bounds the leak and cannot measure it.
* GLEIF relationships are current as of the fetch day, not as of any cutoff.
* Links from organisations to people, vessels or aircraft (1,877 in the file) are dropped, so shared individual owners are not seen.
* Only LEIs the US list gives were looked up (177 of 186 were found in GLEIF). Parents and children found
  that way appear as `lei:` nodes with no other information and are never ranked.
