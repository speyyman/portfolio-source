import { useEffect, useMemo, useRef, useState, type KeyboardEvent } from 'react'

/*
 * Data format (written by analysis/listing-network/report.py):
 * { note, views: [ { pair, cutoff, method, method_used, method_line, backtest, nodes, edges } ] }
 *   nodes: [{ id, kind: 'candidate' | 'seed', rank, score, later, x, y, features, contributions }]   x and y in 0..1
 *   edges: [{ a, b, rel }]
 * The ranked rows are the candidate nodes in rank order. Score is null when a simple rule ordered the rows.
 * Only list IDs, tax numbers and LEIs appear. No names.
 */
type Row = { id: string; rank: number; score: number | null; later?: boolean | null; features?: Record<string, number>; contributions?: Record<string, number> }
type Node = { id: string; kind?: string; x: number; y: number; later?: boolean | null; rank?: number | null; score?: number | null; features?: Record<string, number> | null; contributions?: Record<string, number> | null }
type Edge = { a: string; b: string; kind?: string; rel?: string }
type Backtest = { verdict?: string; best_rule?: string | null; positives?: number; candidates?: number; label?: string }
type RawView = { pair: string; cutoff: string; method: string; method_used?: string; method_line?: string | null; backtest?: Backtest; nodes: Node[]; edges: Edge[] }
type View = RawView & { rows: Row[] }
type Data = { note?: string; views: View[] }

const VERDICT: Record<string, string> = {
  beat: 'The model beat the best simple rule in the backtest.',
  did_not_beat: 'The model did not beat the best simple rule in the backtest.',
  too_few_positives: 'Too few later listings in the backtest for a verdict.',
  no_backtest: 'No backtest yet.',
}

function prepare(d: { note?: string; views: RawView[] }): Data {
  return {
    note: d.note,
    views: d.views.map((v) => ({
      ...v,
      edges: v.edges.map((e) => ({ ...e, kind: e.kind ?? e.rel })),
      rows: v.nodes
        .filter((n) => n.kind === 'candidate')
        .sort((a, b) => (a.rank ?? 0) - (b.rank ?? 0))
        .map((n) => ({ id: n.id, rank: n.rank ?? 0, score: n.score ?? null, later: n.later, features: n.features ?? undefined, contributions: n.contributions ?? undefined })),
    })),
  }
}

export const FIXED_NOTE = 'A ranking for review. It is not a finding about any organisation.'

/** What the measures behind a score are called in the figure. Same names as the charts (analysis/listing-network/build.py). */
const MEASURE: Record<string, string> = {
  days_since_us: 'Days since US listing',
  n_programmes: 'US programmes',
  batch_mate: 'Same action as a seed',
  has_lei: 'Has a company identifier (LEI)',
  action_size: 'Size of its action',
  degree: 'Links',
  seed_nbrs_1: 'Seeds 1 link away',
  seed_nbrs_2: 'Seeds 2 links away',
  ppr: 'Personalised PageRank',
  adamic_adar: 'Adamic-Adar to seeds',
  addr_shares_seed: 'Address shared with a seed',
  addr_shares_any: 'Address shared with anyone',
  gleif_seed: 'Parent company is a seed',
  wcc_has_seed: 'Its group holds a seed',
  wcc_size: 'Size of its group',
}
const METHOD: Record<string, string> = { model: 'Model', recency: 'Most recent US listing first', attributes: 'Attributes rule' }
const LIST = (pair: string) => pair.split('-').map((p) => p.toUpperCase()).join(' to ')

const fmt = (v: number | null | undefined) => (v == null ? '–' : Number.isInteger(v) ? String(v) : v.toFixed(3))
const short = (id: string) => (id.length > 10 ? `${id.slice(0, 4)}…${id.slice(-4)}` : id)

/** A view opens on its highest-ranked organisation that has links to show. */
const opening = (v: View) => Math.max(0, v.rows.findIndex((r) => v.edges.some((e) => e.a === r.id || e.b === r.id)))

function twoHops(sel: string, edges: Edge[]) {
  const adj = new Map<string, Set<string>>()
  for (const e of edges) {
    if (!adj.has(e.a)) adj.set(e.a, new Set())
    if (!adj.has(e.b)) adj.set(e.b, new Set())
    adj.get(e.a)!.add(e.b)
    adj.get(e.b)!.add(e.a)
  }
  const keep = new Set<string>([sel])
  let edge = [sel]
  for (let hop = 0; hop < 2; hop++) {
    const next: string[] = []
    for (const k of edge) for (const m of adj.get(k) ?? []) if (!keep.has(m)) (keep.add(m), next.push(m))
    edge = next
  }
  return keep
}

const CSS = `
.nf { font-family: var(--sans); color: var(--text); }
.nf-note { margin: 0 0 12px; font: 600 var(--t-sm) / 1.5 var(--sans); }
.nf-controls { display: flex; flex-wrap: wrap; gap: 8px 16px; margin-bottom: 12px; }
.nf-controls label { display: flex; flex-direction: column; gap: 2px; font: var(--t-xs) / 1.4 var(--sans); color: var(--text-3); }
.nf-controls select { font: var(--t-sm) / 1.4 var(--sans); color: var(--text); background: var(--surface-0); border: 1px solid var(--rule-strong); padding: 6px 8px; min-height: 36px; }
.nf-grid { display: grid; gap: 16px; grid-template-columns: minmax(0, 1fr); }
@media (min-width: 720px) { .nf-grid { grid-template-columns: minmax(0, 17rem) minmax(0, 1fr); } }
.nf-list { max-height: 22rem; overflow: auto; border: 1px solid var(--rule); background: var(--surface-0); }
.nf-table { width: 100%; border-collapse: collapse; font: var(--t-xs) / 1.4 var(--sans); }
.nf-table th { position: sticky; top: 0; background: var(--surface-2); text-align: left; font-weight: 600; padding: 6px 8px; }
.nf-table td { padding: 6px 8px; border-top: 1px solid var(--rule); white-space: nowrap; }
.nf-table tr[tabindex] { cursor: pointer; }
.nf-table tr[aria-current='true'] td { background: var(--accent-bg); color: var(--accent-ink); }
.nf-table tr:focus-visible { outline: 2px solid var(--focus); outline-offset: -2px; }
.nf-side { min-width: 0; }
.nf-svg { display: block; width: 100%; height: auto; aspect-ratio: 1 / 1; background: var(--surface-0); border: 1px solid var(--rule); }
.nf-svg text { font: 3px var(--sans); fill: var(--text-2); }
.nf-edge { stroke: var(--rule-strong); stroke-width: 0.35; }
.nf-edge.link { stroke: var(--text-3); }
.nf-node { fill: var(--surface-2); stroke: var(--text-2); stroke-width: 0.5; }
.nf-node.candidate { fill: var(--accent); stroke: var(--text); cursor: pointer; }
.nf-node.seed { fill: var(--text-3); }
.nf-node.sel { stroke: var(--focus); stroke-width: 1.2; }
.nf-ring { fill: none; stroke: var(--focus); stroke-width: 0.5; }
.nf-key { display: flex; flex-wrap: wrap; gap: 4px 14px; margin: 8px 0; padding: 0; list-style: none; font: var(--t-xs) / 1.4 var(--sans); color: var(--text-3); }
.nf-dot { color: var(--accent); }
.nf-facts { margin: 8px 0 0; font: var(--t-xs) / 1.5 var(--sans); }
.nf-facts div { display: flex; justify-content: space-between; gap: 12px; border-top: 1px solid var(--rule); padding: 3px 0; }
.nf-facts dt { color: var(--text-3); overflow-wrap: anywhere; }
.nf-facts dd { margin: 0; text-align: right; white-space: nowrap; }
.nf-msg { font: var(--t-sm) / 1.5 var(--sans); color: var(--text-2); }
`

export default function NetworkFigure({ src, n: plate, alt, caption }: { src: string; n?: number; alt?: string; caption?: string }) {
  const [data, setData] = useState<Data | null>(null)
  const [failed, setFailed] = useState(false)
  const [vi, setVi] = useState(0)
  const [sel, setSel] = useState(0)
  const rowRefs = useRef<(HTMLTableRowElement | null)[]>([])
  const id = 'nf'

  useEffect(() => {
    let live = true
    fetch(src)
      .then((r) => (r.ok ? (r.json() as Promise<{ note?: string; views: RawView[] }>) : Promise.reject(new Error(String(r.status)))))
      .then((d) => {
        if (!live) return
        if (!Array.isArray(d.views) || !d.views.length) return setFailed(true)
        const prepared = prepare(d)
        const first = prepared.views[0]!.pair
        const latest = prepared.views.filter((v) => v.pair === first).map((v) => v.cutoff).sort().pop()
        const at = Math.max(0, prepared.views.findIndex((v) => v.pair === first && v.cutoff === latest && v.method === 'model'))
        setVi(at)
        setSel(opening(prepared.views[at]!))
        setData(prepared)
      })
      .catch(() => live && setFailed(true))
    return () => {
      live = false
    }
  }, [src])

  const view = data?.views[vi]
  const pairs = useMemo(() => [...new Set((data?.views ?? []).map((v) => v.pair))], [data])
  const cutoffs = useMemo(() => [...new Set((data?.views ?? []).filter((v) => v.pair === view?.pair).map((v) => v.cutoff))], [data, view?.pair])
  const methods = useMemo(() => [...new Set((data?.views ?? []).filter((v) => v.pair === view?.pair).map((v) => v.method))], [data, view?.pair])
  const row = view?.rows[sel]

  const pick = (cutoff: string, method: string, pair = view!.pair) => {
    let i = data!.views.findIndex((v) => v.pair === pair && v.cutoff === cutoff && v.method === method)
    if (i < 0) i = data!.views.findIndex((v) => v.pair === pair && v.cutoff === cutoff)
    if (i < 0) i = data!.views.findIndex((v) => v.pair === pair)
    if (i >= 0) {
      setVi(i)
      setSel(opening(data!.views[i]!))
    }
  }

  const onKey = (e: KeyboardEvent, count: number) => {
    const last = count - 1
    const next = e.key === 'ArrowDown' ? Math.min(sel + 1, last) : e.key === 'ArrowUp' ? Math.max(sel - 1, 0) : e.key === 'Home' ? 0 : e.key === 'End' ? last : -1
    if (next < 0) return
    e.preventDefault()
    setSel(next)
    rowRefs.current[next]?.focus()
  }

  /** A click on a dot selects its row, and brings the row into view inside the list. */
  const choose = (key: string) => {
    const i = view?.rows.findIndex((r) => r.id === key) ?? -1
    if (i < 0) return
    setSel(i)
    const at = rowRefs.current[i]
    const list = at?.closest('.nf-list')
    if (at && list) list.scrollTop = at.offsetTop - list.clientHeight / 2
  }

  const scene = useMemo(() => {
    if (!view || !row) return null
    const byId = new Map(view.nodes.map((nd) => [nd.id, nd]))
    const keep = twoHops(row.id, view.edges)
    // Bring the part shown to the middle, and closer when it is small.
    const shown = view.nodes.filter((nd) => keep.has(nd.id))
    const [xs, ys] = [shown.map((nd) => nd.x), shown.map((nd) => nd.y)]
    const [mx, my] = [xs, ys].map((v) => (Math.min(...v) + Math.max(...v)) / 2) as [number, number]
    const span = Math.max(Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys))
    const zoom = Math.min(4, 0.76 / Math.max(span, 0.01))
    const at = (nd: { x: number; y: number }) => ({ x: (nd.x - mx) * zoom * 100 + 50, y: (nd.y - my) * zoom * 100 + 51 })
    return {
      at,
      nodes: shown,
      edges: view.edges.filter((e) => keep.has(e.a) && keep.has(e.b) && byId.has(e.a) && byId.has(e.b)),
      byId,
      later: new Set(view.rows.filter((r) => r.later).map((r) => r.id)),
    }
  }, [view, row])

  return (
    <figure id={plate ? `figure-${plate}` : undefined} className="plate live nf" aria-labelledby={`${id}-caption`}>
      <style>{CSS}</style>
      <p className="plate-label"><span>The network around the top of the list</span></p>
      <div className="plate-area">
        <p className="nf-note">{data?.note ?? FIXED_NOTE}</p>
        <noscript>
          <p className="nf-msg">This figure needs JavaScript. It shows a ranked table of organisation IDs and the links around the selected one. The ranking is also in the review tool&apos;s output. {FIXED_NOTE}</p>
        </noscript>
        {!data && !failed && <p className="nf-msg" role="status">Loading the ranking…</p>}
        {failed && <p className="nf-msg" role="status">The ranking file could not be loaded. The review tool writes the same table. {FIXED_NOTE}</p>}
        {data && view && (
          <>
            <div className="nf-controls">
              <label>
                Lists
                <select value={view.pair} onChange={(e) => pick(view.cutoff, view.method, e.currentTarget.value)}>
                  {pairs.map((p) => (
                    <option key={p} value={p}>{LIST(p)}</option>
                  ))}
                </select>
              </label>
              <label>
                Cutoff date
                <select value={view.cutoff} onChange={(e) => pick(e.currentTarget.value, view.method)}>
                  {cutoffs.map((c) => (
                    <option key={c} value={c}>{c}</option>
                  ))}
                </select>
              </label>
              <label>
                Method
                <select value={view.method} onChange={(e) => pick(view.cutoff, e.currentTarget.value)}>
                  {methods.map((m) => (
                    <option key={m} value={m}>{METHOD[(m === view.method && view.method_used) || m] ?? m}</option>
                  ))}
                </select>
              </label>
            </div>
            <p className="nf-msg" role="status">
              {VERDICT[view.backtest?.verdict ?? 'no_backtest']}
              {view.method_used && view.method_used !== view.method ? ' So this list is in the order of that rule, the most recent US listing first, and has no scores.' : ''}
            </p>
            <div className="nf-grid">
              <div className="nf-list">
                <table className="nf-table" aria-label="Ranked organisation IDs. Arrow keys move between rows.">
                  <thead>
                    <tr><th scope="col">Rank</th><th scope="col">ID</th><th scope="col">Score</th><th scope="col">Later</th></tr>
                  </thead>
                  <tbody>
                    {view.rows.map((r, i) => (
                      <tr
                        key={r.id}
                        ref={(el) => { rowRefs.current[i] = el }}
                        tabIndex={i === sel ? 0 : -1}
                        aria-current={i === sel ? 'true' : undefined}
                        onClick={() => setSel(i)}
                        onKeyDown={(e) => onKey(e, view.rows.length)}
                      >
                        <td>{r.rank}</td>
                        <td>{short(r.id)}</td>
                        <td>{fmt(r.score)}</td>
                        <td>{r.later ? 'yes' : ''}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <div className="nf-side">
                {scene && row && (
                  <svg className="nf-svg" viewBox="0 0 100 100" role="img" aria-label={alt ?? `Links around organisation ${row.id}, ranked ${row.rank}.`}>
                    {scene.edges.map((e, i) => {
                      const a = scene.byId.get(e.a)!
                      const b = scene.byId.get(e.b)!
                      const [p, q] = [scene.at(a), scene.at(b)]
                      return <line key={i} className={`nf-edge ${e.kind ?? ''}`} x1={p.x} y1={p.y} x2={q.x} y2={q.y} />
                    })}
                    {scene.nodes.map((nd) => {
                      const { x, y } = scene.at(nd)
                      const isSel = nd.id === row.id
                      const later = nd.later ?? scene.later.has(nd.id)
                      const kind = nd.kind ?? 'other'
                      return (
                        <g key={nd.id}>
                          {kind === 'seed' ? (
                            <rect className={`nf-node seed${isSel ? ' sel' : ''}`} x={x - 1.6} y={y - 1.6} width={3.2} height={3.2} />
                          ) : (
                            <circle className={`nf-node ${kind}${isSel ? ' sel' : ''}`} cx={x} cy={y} r={kind === 'candidate' ? 2.2 : 1.6} onClick={kind === 'candidate' ? () => choose(nd.id) : undefined} />
                          )}
                          {later && <circle className="nf-ring" cx={x} cy={y} r={3.6} />}
                          {(isSel || kind === 'candidate') && <text x={x} y={y - 4.6} textAnchor="middle">{short(nd.id)}</text>}
                        </g>
                      )
                    })}
                  </svg>
                )}
                {scene && scene.nodes.length < 2 && <p className="nf-msg">No close link to a seed, so there is nothing to draw around it.</p>}
                <ul className="nf-key" aria-label="Key">
                  <li><span className="nf-dot">●</span> candidate</li>
                  <li>■ seed</li>
                  <li>○ other link</li>
                  <li>◎ listed later</li>
                </ul>
                {row && (
                  <dl className="nf-facts" aria-live="polite">
                    <div><dt>ID</dt><dd>{row.id}</dd></div>
                    <div><dt>Rank</dt><dd>{row.rank}</dd></div>
                    <div><dt>Score</dt><dd>{fmt(row.score)}</dd></div>
                    <div><dt>Listed later</dt><dd>{row.later ? 'yes' : 'no'}</dd></div>
                    {row.contributions && <div><dt>In brackets: what each measure adds to the score</dt><dd /></div>}
                    {Object.entries(row.features ?? {}).map(([k, v]) => (
                      <div key={k}>
                        <dt>{MEASURE[k] ?? k}</dt>
                        <dd>{fmt(v)}{row.contributions && k in row.contributions ? ` (${row.contributions[k]! >= 0 ? '+' : ''}${fmt(row.contributions[k]!)})` : ''}</dd>
                      </div>
                    ))}
                  </dl>
                )}
              </div>
            </div>
          </>
        )}
      </div>
      <figcaption id={`${id}-caption`}>{caption ?? 'Each dot is an organisation on the US list. Pick a date to see the top of the list at that date. Select a row to see its links and why it scored as it did.'}</figcaption>
    </figure>
  )
}
