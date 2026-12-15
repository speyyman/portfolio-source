// Feature queries for the listing-network graph, all "as of" one cutoff date.
// neo4j_backend.py reads this file. Each block starts with a line "// @name <id>".
// Lines that start with "//" inside a block are comments and are dropped before the block runs.
//
// Parameters
//   $cut           cutoff date as text, "YYYY-MM-DD". Only organisations US-listed before $cut count.
//   $min_us_date   first US listing date a candidate may have, "2022-02-24".
//   $graph         name of the in-memory projection for this cutoff.
//   $seeds         list of Org keys on the UK or EU list before $cut (from the "seeds" block).
//   $sources       the seeds that have at least one link at $cut (restart set for PageRank).
//   $seed          random seed (integer) for Leiden and FastRP.
//   $dim           FastRP embedding dimension.
//
// An organisation is "present at $cut" when it is a listed organisation with us_date before $cut,
// or a GLEIF-only company (listed_us = false), which is present at every cutoff. GLEIF links are
// today's links, so this is a small stated leak. The same rule is in README.md for the Python path.
// A link counts at $cut when both of its ends are present.
//
// Link types read as one undirected simple graph: OWNED_BY, SUPPORTS, ACTS_FOR, LINKED,
// CONSOLIDATED_BY. Parallel links between one pair count once. Address nodes are not part of it.
//
// Written against the GDS manual for the 2026.09 line (checked 2026-12-15). Not run on a database.

// @name seeds
MATCH (o:Org)
WHERE o.listed_us AND o.us_date < date($cut)
  AND ((o.uk_date IS NOT NULL AND o.uk_date < date($cut))
    OR (o.eu_date IS NOT NULL AND o.eu_date < date($cut)))
RETURN o.key AS key
ORDER BY key;

// @name candidates
MATCH (o:Org)
WHERE o.listed_us AND o.us_date < date($cut) AND o.us_date >= date($min_us_date)
  AND size(coalesce(o.inn, [])) > 0
  AND NOT (o.uk_date IS NOT NULL AND o.uk_date < date($cut))
  AND NOT (o.eu_date IS NOT NULL AND o.eu_date < date($cut))
RETURN o.key AS key
ORDER BY key;

// @name nongraph
MATCH (o:Org)
WHERE o.listed_us AND o.us_date < date($cut)
RETURN o.key AS key, o.ofac_id AS ofac_id,
       duration.inDays(o.us_date, date($cut)).days AS days_since_us,
       size(coalesce(o.programmes, [])) AS n_programmes,
       o.lei IS NOT NULL AS has_lei
ORDER BY key;

// @name actions
// batch_mate: another organisation in the same OFAC action is a seed. action_size: organisations
// added in that action.
MATCH (o:Org)-[:IN_ACTION]->(x:Action)
WHERE o.listed_us AND o.us_date < date($cut)
WITH x, collect(o.key) AS members
WITH members, size(members) AS action_size,
     size([k IN members WHERE k IN $seeds]) AS seeds_in
UNWIND members AS key
RETURN key, action_size,
       (seeds_in - CASE WHEN key IN $seeds THEN 1 ELSE 0 END) > 0 AS batch_mate
ORDER BY key;

// @name project
// Cypher projection, one undirected simple graph per cutoff. A null target (no partner with a
// larger key) projects the source as an unconnected node.
MATCH (a:Org)
WHERE (NOT a.listed_us OR a.us_date < date($cut))
OPTIONAL MATCH (a)-[:OWNED_BY|SUPPORTS|ACTS_FOR|LINKED|CONSOLIDATED_BY]-(b:Org)
WHERE a.key < b.key AND (NOT b.listed_us OR b.us_date < date($cut))
WITH DISTINCT a, b
WITH gds.graph.project($graph, a, b, {}, {undirectedRelationshipTypes: ['*']}) AS g
RETURN g.graphName AS graph, g.nodeCount AS nodes, g.relationshipCount AS rels;

// @name drop
CALL gds.graph.drop($graph, false) YIELD graphName
RETURN graphName;

// @name degree_seeds
// degree: distinct neighbours. seed_nbrs_1: seeds among them. seed_nbrs_2: seeds at distance exactly
// two (neighbours of neighbours, minus the neighbours and the organisation itself), as in features.py.
MATCH (o:Org)
WHERE o.listed_us AND o.us_date < date($cut)
OPTIONAL MATCH (o)-[:OWNED_BY|SUPPORTS|ACTS_FOR|LINKED|CONSOLIDATED_BY]-(n:Org)
WHERE n <> o AND (NOT n.listed_us OR n.us_date < date($cut))
WITH o, collect(DISTINCT n) AS n1
WITH o, n1, [x IN n1 | x.key] AS k1
UNWIND CASE WHEN size(n1) = 0 THEN [null] ELSE n1 END AS n
OPTIONAL MATCH (n)-[:OWNED_BY|SUPPORTS|ACTS_FOR|LINKED|CONSOLIDATED_BY]-(m:Org)
WHERE m <> o AND (NOT m.listed_us OR m.us_date < date($cut))
WITH o, k1, collect(DISTINCT m.key) AS k2
RETURN o.key AS key,
       size(k1) AS degree,
       size([k IN k1 WHERE k IN $seeds]) AS seed_nbrs_1,
       size([k IN k2 WHERE NOT k IN k1 AND k IN $seeds]) AS seed_nbrs_2
ORDER BY key;

// @name adamic_adar
// For each organisation c: sum over seeds s and common neighbours n of 1 / ln(degree of n).
// Degree is the number of distinct present neighbours, as in the projected graph.
MATCH (n:Org)
WHERE (NOT n.listed_us OR n.us_date < date($cut))
MATCH (n)-[:OWNED_BY|SUPPORTS|ACTS_FOR|LINKED|CONSOLIDATED_BY]-(m:Org)
WHERE m <> n AND (NOT m.listed_us OR m.us_date < date($cut))
WITH n, collect(DISTINCT m) AS nbrs
WITH n, nbrs, size(nbrs) AS deg, [x IN nbrs WHERE x.key IN $seeds] AS ss
WHERE deg >= 2 AND size(ss) > 0
UNWIND nbrs AS c
UNWIND ss AS s
WITH n, deg, c, s
WHERE s <> c AND c.listed_us
RETURN c.key AS key, sum(1.0 / log(toFloat(deg))) AS adamic_adar
ORDER BY key;

// @name addresses
MATCH (o:Org)-[:AT]->(:Address)<-[:AT]-(p:Org)
WHERE o <> p
  AND o.listed_us AND o.us_date < date($cut)
  AND p.listed_us AND p.us_date < date($cut)
WITH o, count(DISTINCT p) AS any_n,
     count(DISTINCT CASE WHEN p.key IN $seeds THEN p END) AS seed_n
RETURN o.key AS key, any_n > 0 AS addr_shares_any, seed_n > 0 AS addr_shares_seed
ORDER BY key;

// @name gleif_seed
// A direct or ultimate parent or child of the organisation is a seed.
MATCH (o:Org)-[:CONSOLIDATED_BY]-(s:Org)
WHERE o <> s AND o.listed_us AND o.us_date < date($cut) AND s.key IN $seeds
RETURN DISTINCT o.key AS key
ORDER BY key;

// @name wcc
// GDS manual: algorithms/wcc. Component ids are arbitrary, so only the grouping is used.
CALL gds.wcc.stream($graph) YIELD nodeId, componentId
WITH gds.util.asNode(nodeId) AS o, componentId
WITH componentId, collect(o.key) AS keys
WITH componentId, keys, size(keys) AS wcc_size,
     any(k IN keys WHERE k IN $seeds) AS wcc_has_seed
UNWIND keys AS key
RETURN key, componentId AS component, wcc_size, wcc_has_seed
ORDER BY key;

// @name ppr
// Personalised PageRank from the seeds. GDS manual: algorithms/page-rank, parameter sourceNodes.
// The caller must not run this block with an empty $sources list, because an empty sourceNodes
// list means ordinary PageRank.
MATCH (s:Org)
WHERE s.key IN $sources
WITH collect(s) AS sources
CALL gds.pageRank.stream($graph, {
  sourceNodes: sources,
  dampingFactor: 0.85,
  maxIterations: 100,
  tolerance: 1e-10
}) YIELD nodeId, score
RETURN gds.util.asNode(nodeId).key AS key, score
ORDER BY key;

// @name leiden
// Optional extra, Neo4j path only. GDS manual: algorithms/leiden. One thread and a fixed seed.
CALL gds.leiden.stream($graph, {randomSeed: $seed, concurrency: 1})
YIELD nodeId, communityId
WITH gds.util.asNode(nodeId) AS o, communityId
WITH communityId, collect(o.key) AS keys
WITH communityId, keys, size(keys) AS community_size,
     size([k IN keys WHERE k IN $seeds]) AS seeds_in
UNWIND keys AS key
RETURN key, communityId AS community, community_size,
       toFloat(seeds_in) / community_size AS seed_share
ORDER BY key;

// @name fastrp
// Optional extra, Neo4j path only. GDS manual: machine-learning/node-embeddings/fastrp.
CALL gds.fastRP.stream($graph, {embeddingDimension: $dim, randomSeed: $seed, concurrency: 1})
YIELD nodeId, embedding
RETURN gds.util.asNode(nodeId).key AS key, embedding
ORDER BY key;
