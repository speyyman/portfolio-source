// Schema for the listing-network graph. Written for Neo4j 5 or later (2026.x).
// Each statement ends with a semicolon. neo4j_backend.py runs them one at a time.
// Every statement is safe to run again (IF NOT EXISTS).
//
// Node labels
//   Org        a sanctioned organisation (key "ofac:<id>") or a parent or child company that only
//              GLEIF gives (key "lei:<LEI>", listed_us = false). People, vessels and aircraft are
//              never loaded.
//   Address    a normalised address, keyed by the hash from out/edges.json, with country only.
//   Action     one OFAC publication date.
//   Programme  one OFAC sanctions programme code.
//
// Org properties
//   key, ofac_id, inn (list of tax numbers, may be empty), lei, country, programmes (list of text),
//   listed_us (boolean),
//   us_date, uk_date, eu_date (Cypher date values or absent).
//   No name is stored anywhere in this graph.
//
// Relationship types
//   OWNED_BY, SUPPORTS, ACTS_FOR   OFAC organisation to organisation links, source "OFAC"
//   LINKED {ofac_type}             the rarer OFAC link types
//   CONSOLIDATED_BY {kind}         GLEIF parent link, kind is "direct" or "ultimate"
//   AT                             Org to Address
//   IN_ACTION                      Org to Action
//   UNDER                          Org to Programme

CREATE CONSTRAINT org_key IF NOT EXISTS FOR (o:Org) REQUIRE o.key IS UNIQUE;
CREATE CONSTRAINT address_key IF NOT EXISTS FOR (a:Address) REQUIRE a.key IS UNIQUE;
CREATE CONSTRAINT action_date IF NOT EXISTS FOR (x:Action) REQUIRE x.date IS UNIQUE;
CREATE CONSTRAINT programme_code IF NOT EXISTS FOR (p:Programme) REQUIRE p.code IS UNIQUE;
// No index on inn: it is a list property, which a range index does not serve. Looking up by tax
// number is not needed here, because the feature queries start from key and dates.
CREATE INDEX org_lei IF NOT EXISTS FOR (o:Org) ON (o.lei);
CREATE INDEX org_us_date IF NOT EXISTS FOR (o:Org) ON (o.us_date);
