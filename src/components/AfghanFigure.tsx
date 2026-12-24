import { useEffect, useRef, useState, type ReactNode } from 'react'

/*
 * The ten figures of the Afghanistan page. Each takes the compact data its analysis folder writes (analysis/afghanistan-*),
 * draws it twice (a wide and a narrow cut, chosen by CSS) and keeps a table of the values. The server renders the finished
 * drawing, so it reads without scripts, in print and with reduced motion. Scripts add the draw-in and the controls.
 */

/* eslint-disable @typescript-eslint/no-explicit-any */
type Props = { kind: keyof typeof FIGURES; n: number; title: string; data: any; children?: ReactNode }
type Ctl = { ready: boolean }

const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
const month = (m: string) => `${MONTHS[Number(m.slice(5, 7)) - 1]} ${m.slice(0, 4)}`
const fmt = (v: number) => v.toLocaleString('en-US')
const mil = (v: number) => (v / 1e6).toFixed(1)
const short = (v: number) => (Math.abs(v) >= 1e9 ? `${+(v / 1e9).toFixed(1)}bn` : Math.abs(v) >= 1e6 ? `${+(v / 1e6).toFixed(1)}m` : Math.abs(v) >= 1000 ? `${+(v / 1000).toFixed(1)}k` : String(+v.toFixed(1)))
const lin = (d0: number, d1: number, r0: number, r1: number) => (v: number) => r0 + ((v - d0) / (d1 - d0 || 1)) * (r1 - r0)
const path = (pts: [number, number][]) => pts.map(([x, y], i) => `${i ? 'L' : 'M'}${x.toFixed(1)} ${y.toFixed(1)}`).join('')

/** A rectangle whose place and size can move when the data changes. */
function Bar({ x, y, w, h, c, o, cls = 'grow', title }: { x: number; y: number; w: number; h: number; c: string; o?: number; cls?: string; title?: string }) {
  const box = { x, y, width: Math.max(w, 0), height: Math.max(h, 0) }
  return (
    <rect className={`move ${cls}`} {...box} style={{ ...box, fill: c, fillOpacity: o }}>
      {title && <title>{title}</title>}
    </rect>
  )
}

const T = ({ x, y, a = 'start', c, children, b }: { x: number; y: number; a?: 'start' | 'middle' | 'end'; c?: string; children: ReactNode; b?: boolean }) => (
  <text x={x} y={y} textAnchor={a} style={{ fill: c ?? 'var(--text-2)', fontWeight: b ? 700 : 400 }}>{children}</text>
)

function Axis({ x0, x1, ticks, y, label }: { x0: number; x1: number; ticks: number[]; y: (v: number) => number; label?: (v: number) => string }) {
  return (
    <g>
      {ticks.map((t) => (
        <g key={t}>
          <line x1={x0} x2={x1} y1={y(t)} y2={y(t)} style={{ stroke: 'var(--rule)' }} />
          <T x={x0 - 6} y={y(t) + 4} a="end" c="var(--text-3)">{(label ?? short)(t)}</T>
        </g>
      ))}
    </g>
  )
}

/** Draws the same chart at two widths. CSS shows the one that fits. */
function Chart({ label, height, draw }: { label: string; height: number | ((w: number) => number); draw: (w: number) => ReactNode }) {
  return (
    <>
      {[680, 320].map((w) => {
        const h = typeof height === 'number' ? height : height(w)
        return (
          <svg key={w} className={w === 320 ? 'af-narrow' : 'af-wide'} viewBox={`0 0 ${w} ${h}`} role="img" aria-label={label}>
            {draw(w)}
          </svg>
        )
      })}
    </>
  )
}

function Buttons<V extends string | number>({ label, options, value, onPick, ready }: { label: string; options: [V, string][]; value: V; onPick: (v: V) => void; ready: boolean }) {
  return (
    <div className="af-buttons" role="group" aria-label={label}>
      {options.map(([v, text]) => (
        <button key={v} type="button" disabled={!ready} aria-pressed={v === value} onClick={() => onPick(v)}>{text}</button>
      ))}
    </div>
  )
}

function Slider({ id, label, min, max, value, shown, onChange, ready }: { id: string; label: string; min: number; max: number; value: number; shown: string; onChange: (v: number) => void; ready: boolean }) {
  return (
    <div className="control af-control">
      <label htmlFor={id}>{label}</label>
      <input id={id} type="range" min={min} max={max} value={value} disabled={!ready} aria-valuetext={shown} onChange={(e) => onChange(Number(e.currentTarget.value))} />
      <output htmlFor={id}>{shown}</output>
    </div>
  )
}

function Values({ head, rows, note }: { head: string[]; rows: (string | number)[][]; note?: string }) {
  return (
    <details className="af-values">
      <summary>Table of values</summary>
      {note && <p>{note}</p>}
      <div className="af-scroll" tabIndex={0}>
        <table>
          <thead>
            <tr>{head.map((h) => <th key={h} scope="col">{h}</th>)}</tr>
          </thead>
          <tbody>
            {rows.map((r, i) => (
              <tr key={i}>{r.map((v, j) => <td key={j}>{typeof v === 'number' && !(j === 0 && v > 1900 && v < 2100) ? fmt(v) : v}</td>)}</tr>
            ))}
          </tbody>
        </table>
      </div>
    </details>
  )
}

const Key = ({ items }: { items: [string, string][] }) => (
  <p className="af-key">
    {items.map(([c, t]) => <span key={t}><i style={{ background: c }} />{t}</span>)}
  </p>
)

/* ---- 1. recorded deaths and the break */

function Deaths({ data, ready }: { data: any } & Ctl) {
  const found = data.fits.findIndex((f: any) => f.month === data.found)
  const [i, setI] = useState(found)
  const [log, setLog] = useState(false)
  const fit = data.fits[i]
  const n = data.months.length
  const prelim = data.months.indexOf(data.preliminaryFrom)
  const change = fit.ratio < 1 ? `down ${Math.round(100 * (1 - fit.ratio))}%` : `up ${fit.ratio.toFixed(1)} times`
  return (
    <>
      <Buttons label="Scale" ready={ready} value={log ? 'log' : 'linear'} onPick={(v) => setLog(v === 'log')} options={[['linear', 'Linear scale'], ['log', 'Log scale']]} />
      <Chart
        label={`Recorded deaths each month from January 2018 to November 2026. They fall sharply in ${month(data.found)} and stay far lower.`}
        height={(w) => (w > 400 ? 340 : 280)}
        draw={(w) => {
          const h = w > 400 ? 340 : 280
          const x = lin(0, n - 1, 40, w - 6)
          const top = Math.max(...data.high)
          const y = log ? (v: number) => lin(0, Math.log10(top), h - 26, 14)(Math.log10(Math.max(v, 1))) : lin(0, top, h - 26, 14)
          const line = (a: number, b: number) => path(data.best.slice(a, b).map((v: number, j: number) => [x(a + j), y(v)]))
          const band = path(data.high.map((v: number, j: number) => [x(j), y(Math.min(v, top))])) + path([...data.low].map((v: number, j: number) => [x(j), y(v)] as [number, number]).reverse()).replace('M', 'L') + 'Z'
          const bx = x(data.months.indexOf(fit.month))
          return (
            <>
              <Axis x0={40} x1={w - 6} y={y} ticks={log ? [1, 10, 100, 1000] : [0, 2000, 4000, 6000, 8000]} />
              {data.months.map((m: string, j: number) => (m.endsWith('-01') && (w > 400 || Number(m.slice(0, 4)) % 2 === 0) ? <T key={m} x={x(j)} y={h - 8} a="middle" c="var(--text-3)">{m.slice(0, 4)}</T> : null))}
              <path d={band} className="fade" style={{ fill: 'var(--rec)', fillOpacity: 0.22 }} />
              <path d={line(0, prelim)} pathLength={1} className="draw" style={{ fill: 'none', stroke: 'var(--rec)', strokeWidth: 2 }} />
              <path d={line(prelim - 1, n)} className="fade" style={{ fill: 'none', stroke: 'var(--rec)', strokeWidth: 1.5, strokeOpacity: 0.55 }} />
              <path d={path(fit.fitted.map((v: number, j: number) => [x(j), y(Math.min(v, top * 1.02))]))} style={{ fill: 'none', stroke: 'var(--met)', strokeWidth: 1.5, strokeDasharray: '5 3' }} />
              <line x1={bx} x2={bx} y1={10} y2={h - 26} style={{ stroke: 'var(--text)', strokeWidth: 1 }} />
              <T x={bx + 5} y={20} b>{month(fit.month)}</T>
              <T x={w - 6} y={34} a="end" c="var(--text-3)">2026 is preliminary</T>
            </>
          )
        }}
      />
      <Key items={[['var(--rec)', 'Best estimate, shaded from low to high'], ['var(--met)', 'Fitted line for the chosen break']]} />
      <Slider id="af-break" label="Assumed break" ready={ready} min={0} max={data.fits.length - 1} value={i} shown={month(fit.month)} onChange={setI} />
      <p className="af-read" aria-live="polite">
        With the break at {month(fit.month)}, the level steps {change}{fit.hi < 1 ? ` (95% range ${Math.round(100 * (1 - fit.hi))}% to ${Math.round(100 * (1 - fit.lo))}%)` : ''}. Misfit {fmt(fit.deviance)}
        {i === found ? ', the lowest of any month tried.' : `, against ${fmt(data.fits[found].deviance)} at ${month(data.found)}.`}
      </p>
      {i !== found && <Buttons label="Reset" ready={ready} value="" onPick={() => setI(found)} options={[['best', `Return to ${month(data.found)}`]]} />}
      <Values head={['Year', 'Months', 'Events', 'Best', 'Low', 'High']} rows={data.yearly.map((r: any) => [r.year, r.months, r.events, r.best, r.low, r.high])} note="2026 covers January to November and is preliminary." />
    </>
  )
}

/* ---- 2. first counts and final counts */

function Revisions({ data, ready }: { data: any } & Ctl) {
  const [type, setType] = useState('All')
  const [sel, setSel] = useState<number | null>(null)
  const rows = MONTHS.map((_, m) => {
    const key = `2025-${String(m + 1).padStart(2, '0')}`
    const cells = data.cells.filter((c: any) => c.month === key && (type === 'All' || c.type === type))
    return { m, first: cells.reduce((s: number, c: any) => s + c.first, 0), final: cells.reduce((s: number, c: any) => s + c.final, 0) }
  })
  const top = Math.max(...rows.map((r) => Math.max(r.first, r.final)), 5) * 1.1
  return (
    <>
      <Buttons label="Type of violence" ready={ready} value={type} onPick={setType} options={['All', 'State-based', 'Non-state', 'One-sided'].map((t) => [t, t] as [string, string])} />
      <Chart
        label="For each month of 2025, the deaths in the first count and in the final count. The two are close in every month."
        height={260}
        draw={(w) => {
          const x = lin(0, 11, 50, w - 16)
          const y = lin(0, top, 232, 14)
          const step = Math.ceil(top / 4 / 5) * 5
          return (
            <>
              <Axis x0={36} x1={w - 6} y={y} ticks={[0, step, 2 * step, 3 * step]} />
              {rows.map((r) => (
                <g key={r.m} onMouseEnter={() => setSel(r.m)} onClick={() => setSel(r.m)}>
                  <rect x={x(r.m) - (w > 400 ? 24 : 11)} y={0} width={w > 400 ? 48 : 22} height={240} style={{ fill: 'transparent' }} />
                  <line x1={x(r.m) - 3} x2={x(r.m) + 3} y1={y(r.first)} y2={y(r.final)} style={{ stroke: 'var(--rule-strong)', strokeWidth: 2 }} />
                  <circle className="move fade" cx={x(r.m) - 3} cy={y(r.first)} r={4.5} style={{ cy: y(r.first), fill: 'none', stroke: 'var(--img)', strokeWidth: 2 }} />
                  <circle className="move fade" cx={x(r.m) + 3} cy={y(r.final)} r={3.5} style={{ cy: y(r.final), fill: 'var(--rec)' }} />
                  <T x={x(r.m)} y={254} a="middle" c="var(--text-3)">{MONTHS[r.m]!.slice(0, w > 400 ? 3 : 1)}</T>
                </g>
              ))}
            </>
          )
        }}
      />
      <Key items={[['var(--img)', 'First count (ring)'], ['var(--rec)', 'Final count (dot)']]} />
      <p className="af-read" aria-live="polite">{sel === null ? 'Point at a month, or tap it, to read both counts.' : `${MONTHS[sel]} 2025: ${fmt(rows[sel]!.first)} deaths in the first count, ${fmt(rows[sel]!.final)} in the final one.`}</p>
      <Values head={['Month', 'First count', 'Final count']} rows={rows.map((r) => [MONTHS[r.m]!, r.first, r.final])} note={`Deaths in 2025, ${type === 'All' ? 'all types' : type}.`} />
    </>
  )
}

/* ---- 3. appeals and money */

function Appeals({ data, ready }: { data: any } & Ctl) {
  const [per, setPer] = useState(false)
  const rows = per ? data.years.filter((r: any) => r.per_person) : data.years
  return (
    <>
      <Buttons label="Measure" ready={ready} value={per ? 'per' : 'usd'} onPick={(v) => setPer(v === 'per')} options={[['usd', 'Dollars'], ['per', 'Dollars per person in need']]} />
      <Chart
        label={per ? 'Money recorded per person in need, 2022 to 2026, in current dollars.' : 'Asked for and recorded for the Afghanistan appeal, 2018 to 2027. Both fall after 2022.'}
        height={270}
        draw={(w) => {
          const slot = (w - 46) / rows.length
          const top = per ? 150 : 5e9
          const y = lin(0, top, 240, 16)
          return (
            <>
              <Axis x0={40} x1={w - 4} y={y} ticks={per ? [0, 50, 100, 150] : [0, 1e9, 2e9, 3e9, 4e9, 5e9]} label={(v) => `$${short(v)}`} />
              {rows.map((r: any, i: number) => {
                const x = 44 + i * slot
                const b = slot * 0.72
                return (
                  <g key={r.year} opacity={r.year === 2027 ? 0.6 : 1}>
                    {per ? (
                      <>
                        <Bar x={x} y={y(r.per_person)} w={b} h={240 - y(r.per_person)} c="var(--rec)" />
                        <T x={x + b / 2} y={y(r.per_person) - 5} a="middle" b>${Math.round(r.per_person)}</T>
                      </>
                    ) : (
                      <>
                        <rect x={x} y={y(r.asked)} width={b} height={240 - y(r.asked)} style={{ fill: 'none', stroke: 'var(--neu)' }} />
                        <Bar x={x} y={y(r.recorded)} w={b} h={240 - y(r.recorded)} c="var(--rec)" title={`${r.year}: asked $${short(r.asked)}, recorded $${short(r.recorded)}`} />
                        {r.year === 2026 && <Bar x={x} y={y(r.recorded)} w={b} h={y(data.sameYear2026) - y(r.recorded)} c="var(--img)" title="Money given in earlier years" />}
                      </>
                    )}
                    <T x={x + b / 2} y={256} a="middle" c="var(--text-3)">{w > 400 ? r.year : `'${String(r.year).slice(2)}`}</T>
                  </g>
                )
              })}
            </>
          )
        }}
      />
      {!per && <Key items={[['var(--neu)', 'Asked (outline)'], ['var(--rec)', 'Recorded'], ['var(--img)', 'Of the 2026 money, given in earlier years']]} />}
      <Values
        head={['Year', 'Asked, $', 'Recorded, $', 'Funded %', 'People in need', '$ per person']}
        rows={data.years.map((r: any) => [r.year, r.asked, r.recorded || 'none yet', r.recorded ? r.funded_percent : '', r.in_need ?? '', r.per_person ?? ''])}
        note="Current US dollars. 2021 adds the yearly plan and the flash appeal. 2027 is a plan published on 14 December 2026."
      />
    </>
  )
}

/* ---- 4. hunger or population */

function Hunger({ data, ready }: { data: any } & Ctl) {
  const [mode, setMode] = useState('people')
  const b = data.bridge
  const steps: [string, string, number, number, string, string][] = [
    ['Winter 2021 to 2022', '2021', 0, b.people_before, 'var(--neu)', `${mil(b.people_before)}m`],
    ['Lower share hungry', 'Share', b.people_before + b.rate_part, b.people_before, 'var(--met)', `−${mil(-b.rate_part)}m`],
    ['More people', 'People', b.people_before + b.rate_part, b.people_after, 'var(--img)', `+${mil(b.population_part)}m`],
    ['Winter 2026 to 2027', '2026', 0, b.people_after, 'var(--neu)', `${mil(b.people_after)}m`],
  ]
  return (
    <>
      <Buttons label="Measure" ready={ready} value={mode} onPick={setMode} options={[['people', 'People: what changed'], ['share', 'Share of the population']]} />
      <Chart
        label={mode === 'people' ? `The count fell from ${mil(b.people_before)} to ${mil(b.people_after)} million. A lower share took off ${mil(-b.rate_part)} million and population growth added ${mil(b.population_part)} million.` : 'Share of the population in crisis hunger or worse in each winter projection.'}
        height={270}
        draw={(w) => {
          if (mode === 'people') {
            const slot = (w - 44) / 4
            const y = lin(0, 25e6, 240, 16)
            return (
              <>
                <Axis x0={38} x1={w - 4} y={y} ticks={[0, 10e6, 20e6]} />
                {steps.map(([long, brief, lo, hi, c, text], i) => (
                  <g key={brief}>
                    <Bar x={44 + i * slot} y={y(hi)} w={slot * 0.7} h={y(lo) - y(hi)} c={c} />
                    <T x={44 + i * slot + slot * 0.35} y={y(hi) - 5} a="middle" b>{text}</T>
                    <T x={44 + i * slot + slot * 0.35} y={256} a="middle" c="var(--text-3)">{w > 400 ? long : brief}</T>
                  </g>
                ))}
              </>
            )
          }
          const rows = data.winters.filter((r: any) => r.share)
          const slot = (w - 44) / rows.length
          const y = lin(0, 60, 240, 16)
          return (
            <>
              <Axis x0={38} x1={w - 4} y={y} ticks={[0, 20, 40, 60]} label={(v) => `${v}%`} />
              {rows.map((r: any, i: number) => (
                <g key={r.winter}>
                  <Bar x={44 + i * slot} y={y(r.share)} w={slot * 0.7} h={240 - y(r.share)} c="var(--met)" />
                  <T x={44 + i * slot + slot * 0.35} y={y(r.share) - 5} a="middle" b>{Math.round(r.share)}%</T>
                  <T x={44 + i * slot + slot * 0.35} y={256} a="middle" c="var(--text-3)">{w > 400 ? r.winter.replace(' to ', '–') : `'${r.from.slice(2, 4)}`}</T>
                </g>
              ))}
            </>
          )
        }}
      />
      <Values
        head={['Winter', 'People in phase 3 or worse', 'Share %', 'Population used', 'Emergency (phase 4)']}
        rows={data.winters.map((r: any) => [r.winter, r.people, r.share ?? '', r.population ?? '', r.phase4 ?? ''])}
        note="Projections for each winter. The 2020 to 2021 figure comes from cluster slides and has no share in the data file."
      />
    </>
  )
}

/* ---- 5. recovery */

function Recovery({ data, ready }: { data: any } & Ctl) {
  const [series, setSeries] = useState<'indicators' | 'update'>('indicators')
  const person = data[series].index
  const years = Object.keys(data.output).map(Number)
  return (
    <>
      <Buttons label="Source for output per person" ready={ready} value={series} onPick={setSeries} options={[['indicators', 'Per person: indicators series'], ['update', 'Per person: November 2026 update']]} />
      <Chart
        label="Total output and output per person, 2019 as 100. Total output turns up after 2022. Output per person stays far below 2019."
        height={270}
        draw={(w) => {
          const x = lin(years[0]!, years[years.length - 1]!, 44, w - 40)
          const y = lin(50, 105, 240, 14)
          const pts = (o: any) => Object.keys(o).map((k) => [x(Number(k)), y(o[k])] as [number, number])
          const out = pts(data.output)
          const per = pts(person)
          const last = (o: any) => o[Object.keys(o).pop()!]
          return (
            <>
              <Axis x0={36} x1={w - 4} y={y} ticks={[60, 70, 80, 90, 100]} />
              {years.map((yr) => <T key={yr} x={x(yr)} y={258} a="middle" c="var(--text-3)">{w > 400 ? yr : `'${String(yr).slice(2)}`}</T>)}
              <path d={path(out.slice(0, -2))} pathLength={1} className="draw" style={{ fill: 'none', stroke: 'var(--met)', strokeWidth: 2.5 }} />
              <path d={path(out.slice(-3))} style={{ fill: 'none', stroke: 'var(--met)', strokeWidth: 2.5, strokeDasharray: '5 4' }} />
              <path key={series} d={path(per)} pathLength={1} className={series === 'update' ? 'fade' : 'draw'} style={{ fill: 'none', stroke: 'var(--rec)', strokeWidth: 2.5, strokeDasharray: series === 'update' ? '2 4' : undefined }} />
              {per.map(([px, py], i) => <circle key={i} cx={px} cy={py} r={3} style={{ fill: 'var(--rec)' }} />)}
              <T x={w - 4} y={y(last(data.output)) - 8} a="end" b>{Math.round(last(data.output))}</T>
              <T x={per[per.length - 1]![0]} y={per[per.length - 1]![1] + 18} a="end" b>{Math.round(last(person))}</T>
            </>
          )
        }}
      />
      <Key items={[['var(--met)', 'Total output (dashed where estimated or forecast)'], ['var(--rec)', 'Output per person']]} />
      <Values
        head={['Year', 'Output, million 2015 $', 'Output, 2019 = 100', 'Per person, indicators $', 'Per person, update $']}
        rows={years.map((yr) => [yr, data.outputUsd[yr], data.output[yr], data.indicators.usd[yr] ?? '', data.update.usd[yr] ?? ''])}
        note={`With OCHA population figures, output per person changes by ${data.ocha.change_percent}% from 2021 to 2026, while output changes by ${data.ocha.output_change_percent}%.`}
      />
    </>
  )
}

/* ---- 6. prices */

function Prices({ data, ready }: { data: any } & Ctl) {
  const [item, setItem] = useState(0)
  const [view, setView] = useState('all')
  const it = data.items[item]
  const n = data.months.length
  const series: [string, (number | null)[], string][] = view === 'all' ? [['All markets', it.all, 'var(--rec)']] : [['Provinces next to Pakistan', it.near, 'var(--img)'], ['Provinces far from Pakistan', it.far, 'var(--met)']]
  const gapText = (s: any) => `${s.percent > 0 ? '+' : ''}${s.percent}% (${s.other_dates_as_large} of ${s.other_dates} other dates as large)`
  return (
    <>
      <Buttons label="Price" ready={ready} value={item} onPick={setItem} options={data.items.map((i: any, j: number) => [j, i.label.split(',')[0]] as [number, string])} />
      <Buttons label="Markets" ready={ready} value={view} onPick={setView} options={[['all', 'All markets'], ['split', 'Near and far from Pakistan']]} />
      <Chart
        label={`${it.label}, monthly median of market prices from 2018 to December 2026, with August 2021 and October 2025 marked.`}
        height={260}
        draw={(w) => {
          const x = lin(0, n - 1, 40, w - 6)
          const vals = series.flatMap((s) => s[1].filter((v): v is number => v !== null))
          const lo = Math.min(...vals) * 0.9
          const hi = Math.max(...vals) * 1.05
          const y = lin(lo, hi, 232, 14)
          const step = [1, 2, 5, 10, 20, 50].find((s) => (hi - lo) / s <= 5) ?? 100
          const ticks = []
          for (let t = Math.ceil(lo / step) * step; t <= hi; t += step) ticks.push(t)
          return (
            <>
              <Axis x0={36} x1={w - 4} y={y} ticks={ticks} />
              {data.months.map((m: string, j: number) => (m.endsWith('-01') && (w > 400 || Number(m.slice(0, 4)) % 2 === 0) ? <T key={m} x={x(j)} y={250} a="middle" c="var(--text-3)">{m.slice(0, 4)}</T> : null))}
              {it.shocks.map((s: any) => (
                <line key={s.month} x1={x(data.months.indexOf(s.month))} x2={x(data.months.indexOf(s.month))} y1={14} y2={232} style={{ stroke: 'var(--text-3)', strokeDasharray: '3 3' }} />
              ))}
              {series.map(([name, values, c]) => (
                <path key={`${item}${name}`} d={path(values.map((v, j) => [x(j), y(v ?? 0)] as [number, number]).filter((_, j) => values[j] !== null))} pathLength={1} className="draw" style={{ fill: 'none', stroke: c, strokeWidth: 2 }} />
              ))}
            </>
          )
        }}
      />
      <Key items={series.map((s) => [s[2], s[0]] as [string, string])} />
      <p className="af-read" aria-live="polite">
        Against the earlier trend, all markets: August 2021 {gapText(it.shocks[0])}. October 2025 {gapText(it.shocks[1])}.
        {view === 'split' && ` Near Pakistan ${it.nearGaps['2025-10']}% after October 2025, far from it ${it.farGaps['2025-10']}%.`}
      </p>
      <Values
        head={['Month', ...data.items.map((i: any) => i.label)]}
        rows={data.months.map((m: string, j: number) => [m, ...data.items.map((i: any) => i.all[j] ?? '')]).filter((r: any) => /-(03|06|09|12)$/.test(r[0]) || r[0] === '2021-08' || r[0] === '2025-10')}
        note="Median of markets, in afghanis. The table shows the last month of each quarter and the two marked months."
      />
    </>
  )
}

/* ---- 7. returns */

function Returns({ data, ready }: { data: any } & Ctl) {
  const [view, setView] = useState('borders')
  const [sel, setSel] = useState<number | null>(null)
  const m = data.monthly
  const at = sel === null ? null : m[sel]
  const note = at && data.policy.find((p: any) => p.month === at.month)
  return (
    <>
      <Buttons label="View" ready={ready} value={view} onPick={setView} options={[['borders', '2026 by border'], ['monthly', 'By month, UNHCR-assisted only'], ['two', 'Two counts, Pakistan']]} />
      <Chart
        label={view === 'borders' ? 'Returns from Iran and Pakistan from January to 28 November 2026. Most from Iran were deported. Most from Pakistan were not.' : view === 'monthly' ? 'Registered refugees who returned with UNHCR help, by month, 2025 and 2026.' : 'Two counts of returns from Pakistan in 2026.'}
        height={260}
        draw={(w) => {
          if (view === 'borders') {
            const x = lin(0, 800000, 0, w - 2)
            return (
              <>
                {data.borders.map((b: any, i: number) => {
                  const top = 30 + i * 110
                  return (
                    <g key={b.country}>
                      <T x={0} y={top - 10} b>From {b.country}: {fmt(b.total)}</T>
                      <Bar cls="growx" x={0} y={top} w={x(b.deported)} h={34} c="var(--img)" />
                      <Bar cls="growx" x={x(b.deported)} y={top} w={x(b.not_deported)} h={34} c="var(--neu)" />
                      <T x={0} y={top + 52} c="var(--text-3)">Deported {fmt(b.deported)} ({b.deported_percent}%), others {fmt(b.not_deported)}</T>
                    </g>
                  )
                })}
              </>
            )
          }
          if (view === 'two') {
            const rows: [string, number][] = [['UNHCR', data.two.unhcr], ['Pakistani side, to 5 December', data.two.pakistan_side_to_5_december]]
            const x = lin(0, 900000, 0, w - 2)
            return (
              <>
                {rows.map(([name, v], i) => (
                  <g key={name}>
                    <T x={0} y={40 + i * 90} b>{name}: {fmt(v)}</T>
                    <Bar cls="growx" x={0} y={50 + i * 90} w={x(v)} h={34} c={i ? 'var(--met)' : 'var(--rec)'} />
                  </g>
                ))}
                <T x={0} y={230} c="var(--text-3)">Gap {fmt(data.two.gap)}, {data.two.gap_percent}% of the lower count</T>
              </>
            )
          }
          const slot = (w - 46) / m.length
          const y = lin(0, 140000, 232, 16)
          return (
            <>
              <Axis x0={38} x1={w - 4} y={y} ticks={[0, 50000, 100000]} />
              {data.policy.map((p: any, i: number) => {
                const px = 42 + (m.findIndex((r: any) => r.month === p.month) + 0.5) * slot
                return (
                  <g key={p.month}>
                    <line x1={px} x2={px} y1={14} y2={232} style={{ stroke: 'var(--text-3)', strokeDasharray: '2 3' }} />
                    <T x={px} y={12} a="middle" c="var(--text-3)">{i + 1}</T>
                  </g>
                )
              })}
              {m.map((r: any, j: number) => {
                const x = 42 + j * slot
                const b = Math.max(slot - 1.5, 2)
                return (
                  <g key={r.month} onMouseEnter={() => setSel(j)} onClick={() => setSel(j)} opacity={sel === null || sel === j ? 1 : 0.6}>
                    <rect x={x} y={16} width={slot} height={216} style={{ fill: 'transparent' }} />
                    <Bar x={x} y={y(r.Pakistan)} w={b} h={232 - y(r.Pakistan)} c="var(--rec)" />
                    <Bar x={x} y={y(r.Pakistan + r.Iran)} w={b} h={232 - y(r.Iran)} c="var(--img)" />
                    {(r.month.endsWith('-01') || (w > 400 && r.month.endsWith('-07'))) && <T x={x} y={250} c="var(--text-3)">{w > 400 ? `${MONTHS[Number(r.month.slice(5)) - 1]!.slice(0, 3)} ${r.month.slice(0, 4)}` : r.month.slice(0, 4)}</T>}
                  </g>
                )
              })}
            </>
          )
        }}
      />
      {view === 'borders' && <Key items={[['var(--img)', 'Deported'], ['var(--neu)', 'Not recorded as deported']]} />}
      {view === 'monthly' && (
        <>
          <Key items={[['var(--rec)', 'From Pakistan'], ['var(--img)', 'From Iran']]} />
          <ol className="af-notes">{data.policy.map((p: any) => <li key={p.month}>{p.label}</li>)}</ol>
          <p className="af-read" aria-live="polite">{at ? `${month(at.month)}: ${fmt(at.Pakistan)} from Pakistan, ${fmt(at.Iran)} from Iran.${note ? ` ${note.label}.` : ''}` : 'Point at a month, or tap it, to read it.'}</p>
        </>
      )}
      <Values head={['Month', 'From Pakistan', 'From Iran', 'Other', 'Total']} rows={m.map((r: any) => [month(r.month), r.Pakistan, r.Iran, r.other, r.total])} note="Registered refugees who returned with UNHCR help. This is not all returns. The last month is partial." />
    </>
  )
}

/* ---- 8. poppy */

function Poppy({ data, ready }: { data: any } & Ctl) {
  const [i, setI] = useState(data.years.length - 1)
  const [sel, setSel] = useState<string | null>(null)
  const year = data.years[i]
  const nat = data.national[i]
  const most = 125000
  const picked = data.provinces.find((p: any) => p.name === sel)
  const say = (v: number | null) => (v === null ? 'poppy-free (under 100 hectares)' : `${fmt(v)} hectares`)
  const map = (w: number) => {
    const k = Math.cos((34 * Math.PI) / 180)
    const x = lin(60.4 * k, 75 * k, 2, w - 2)
    const scale = (w - 4) / (14.6 * k)
    const py = (lat: number) => 4 + (38.6 - lat) * scale
    const px = (lon: number) => x(lon * k)
    return (
      <>
        {data.provinces.map((p: any) => {
          const v = p.hectares[i]
          return (
            <path
              key={p.name}
              d={p.rings.map((r: [number, number][]) => path(r.map(([lon, lat]) => [px(lon), py(lat)])) + 'Z').join('')}
              onMouseEnter={() => setSel(p.name)}
              onClick={() => setSel(p.name)}
              className="af-province"
              style={{ fill: v ? 'var(--rec)' : 'var(--surface-2)', fillOpacity: v ? 0.15 + 0.85 * Math.sqrt(Math.min(v / most, 1)) : 1, stroke: p.name === sel ? 'var(--text)' : 'var(--rule-strong)', strokeWidth: p.name === sel ? 1.8 : 0.6 }}
            >
              <title>{`${p.name}: ${say(v)}`}</title>
            </path>
          )
        })}
        <path d={path(data.centres.slice(0, i + 1).map((c: any) => [px(c.lon), py(c.lat)]))} style={{ fill: 'none', stroke: 'var(--text)', strokeWidth: 1.5, strokeDasharray: '4 3' }} />
        <circle className="move" cx={px(data.centres[i].lon)} cy={py(data.centres[i].lat)} r={6} style={{ cx: px(data.centres[i].lon), cy: py(data.centres[i].lat), fill: 'var(--text)', stroke: 'var(--bg)', strokeWidth: 2 }} />
      </>
    )
  }
  return (
    <>
      <Slider id="af-year" label="Year" ready={ready} min={0} max={data.years.length - 1} value={i} shown={String(year)} onChange={setI} />
      <div className="af-map">
      <Chart label={`Map of opium poppy by province in ${year}, with the centre of cultivation by area.`} height={(w) => Math.round(((w - 4) / (14.6 * Math.cos((34 * Math.PI) / 180))) * 9.4)} draw={map} />
      </div>
      <p className="af-key">
        {[1000, 10000, 50000, 120000].map((v) => <span key={v}><i style={{ background: 'var(--rec)', opacity: 0.15 + 0.85 * Math.sqrt(v / most) }} />{fmt(v)} ha</span>)}
        <span><i style={{ background: 'var(--surface-2)', border: '1px solid var(--rule-strong)' }} />poppy-free</span>
      </p>
      <p className="af-read" aria-live="polite">
        {year}: {fmt(nat.hectares)} hectares nationally{year === 2026 ? `, range ${fmt(data.interval.hectares[0])} to ${fmt(data.interval.hectares[1])}` : ''}.
        {picked ? ` ${picked.name}: ${say(picked.hectares[i])}.` : ' Point at a province, or tap it, to read it. The dot is the centre of cultivation.'}
      </p>
      <Chart
        label="National poppy area by year. A bar marks the range for 2026."
        height={180}
        draw={(w) => {
          const slot = (w - 44) / data.years.length
          const y = lin(0, 240000, 152, 14)
          return (
            <>
              <Axis x0={38} x1={w - 4} y={y} ticks={[0, 100000, 200000]} />
              {data.national.map((r: any, j: number) => (
                <g key={r.year} onClick={() => setI(j)}>
                  <Bar x={44 + j * slot} y={y(r.hectares)} w={slot * 0.7} h={152 - y(r.hectares)} c="var(--rec)" o={j === i ? 1 : 0.45} />
                  {r.year === 2026 && <line x1={44 + j * slot + slot * 0.35} x2={44 + j * slot + slot * 0.35} y1={y(data.interval.hectares[1])} y2={y(data.interval.hectares[0])} style={{ stroke: 'var(--text)', strokeWidth: 2 }} />}
                  <T x={44 + j * slot + slot * 0.35} y={168} a="middle" c="var(--text-3)">{w > 400 ? r.year : `'${String(r.year).slice(2)}`}</T>
                </g>
              ))}
            </>
          )
        }}
      />
      <Values head={['Province', ...data.years.map(String)]} rows={data.provinces.map((p: any) => [p.name, ...p.hectares.map((v: number | null) => v ?? 'free')])} note="Hectares. Free means under 100 hectares. Boundaries are from OCHA and do not imply endorsement by the United Nations." />
    </>
  )
}

/* ---- 9. disagreements */

function Disputes({ data, ready }: { data: any } & Ctl) {
  const [sel, setSel] = useState(0)
  const top = Math.log(Math.max(...data.rows.map((r: any) => r.ratio)))
  const value = (v: number, unit: string) => (unit === 'US dollars' ? `$${short(v)}` : unit === 'percent' ? `${v}%` : fmt(v))
  const unit = (u: string) => (u === 'US dollars' || u === 'percent' ? '' : ` ${u}`)
  return (
    <>
      <p className="af-hint">Highest figure divided by lowest, on a log scale. Select a row to see who says what.</p>
      <ul className="af-ratios">
        {data.rows.map((r: any, i: number) => (
          <li key={r.what}>
            <button type="button" disabled={!ready} aria-expanded={sel === i} onClick={() => setSel(i)}>
              <span>{r.what}</span>
              <span className="af-ratio"><i className="growx" style={{ width: `${Math.max((100 * Math.log(r.ratio)) / top, 1)}%` }} /></span>
              <b>{r.ratio.toFixed(2)}×</b>
            </button>
            {sel === i && (
              <p>
                Low: {value(r.low, r.unit)}{unit(r.unit)} ({r.low_by}). High: {value(r.high, r.unit)}{unit(r.unit)} ({r.high_by}). {r.note}
              </p>
            )}
          </li>
        ))}
      </ul>
      <Values head={['What is counted', 'Low', 'Who', 'High', 'Who', 'Ratio']} rows={data.rows.map((r: any) => [r.what, value(r.low, r.unit), r.low_by, value(r.high, r.unit), r.high_by, r.ratio])} />
    </>
  )
}

/* ---- 10. women's work and school */

function Women({ data, ready }: { data: any } & Ctl) {
  const [view, setView] = useState('work')
  const years = Object.keys(data.labour.women).map(Number).sort((a, b) => a - b)
  const c = data.cohort
  return (
    <>
      <Buttons label="Subject" ready={ready} value={view} onPick={setView} options={[['work', 'Work'], ['school', 'School']]} />
      <Chart
        label={view === 'work' ? 'Share of women and men in the labour force as modelled by the ILO, with a separate survey of who is employed.' : 'Girls barred from secondary school as counted by UNESCO in 2025 and 2026, beside the higher count by UNICEF.'}
        height={270}
        draw={(w) => {
          if (view === 'school') {
            const y = lin(0, 3, 240, 20)
            const slot = (w - 44) / data.school.length
            return (
              <>
                <Axis x0={38} x1={w - 4} y={y} ticks={[0, 1, 2, 3]} label={(v) => `${v}m`} />
                {data.school.map((s: any, i: number) => {
                  const x = 44 + i * slot + slot * 0.2
                  const v = s.girls_barred_millions
                  const base = data.school[0].girls_barred_millions
                  return (
                    <g key={s.source}>
                      <Bar x={x} y={y(Math.min(v, base))} w={slot * 0.6} h={240 - y(Math.min(v, base))} c="var(--neu)" o={s.by === 'UNICEF' ? 0.45 : 1} />
                      {v > base && <Bar x={x} y={y(v)} w={slot * 0.6} h={y(base) - y(v)} c="var(--img)" o={s.by === 'UNICEF' ? 0.45 : 1} />}
                      <T x={x + slot * 0.3} y={y(v) - 6} a="middle" b>{s.more_than ? `over ${v}m` : `${v}m`}</T>
                      <T x={x + slot * 0.3} y={258} a="middle" c="var(--text-3)">{`${s.by} ${s.year}`}</T>
                    </g>
                  )
                })}
              </>
            )
          }
          const split = w > 400 ? w - 170 : w - 86
          const x = lin(years[0]!, years[years.length - 1]!, 40, split - 24)
          const y = lin(0, 90, 240, 16)
          return (
            <>
              <Axis x0={36} x1={w - 4} y={y} ticks={[0, 20, 40, 60, 80]} label={(v) => `${v}%`} />
              {(['women', 'men'] as const).map((g) => (
                <g key={g}>
                  <path d={path(years.map((yr) => [x(yr), y(data.labour[g][yr])]))} pathLength={1} className="draw" style={{ fill: 'none', stroke: g === 'women' ? 'var(--rec)' : 'var(--neu)', strokeWidth: 2.5 }} />
                  <T x={x(years[0]!)} y={y(data.labour[g][years[0]!]) - 8} b>{g === 'women' ? 'Women' : 'Men'}</T>
                </g>
              ))}
              {[years[0]!, 2020, years[years.length - 1]!].map((yr) => <T key={yr} x={x(yr)} y={258} a="middle" c="var(--text-3)">{yr}</T>)}
              <line x1={split} x2={split} y1={10} y2={244} style={{ stroke: 'var(--rule-strong)' }} />
              <T x={split + 8} y={258} c="var(--text-3)">Survey</T>
              {([['women', data.survey.women_employed_percent, 'var(--rec)'], ['men', data.survey.men_employed_percent, 'var(--neu)']] as const).map(([g, v, col]) => (
                <g key={g}>
                  <circle className="fade" cx={split + 22} cy={y(v)} r={5} style={{ fill: col }} />
                  <T x={split + 32} y={y(v) + 4} b>{v}%</T>
                </g>
              ))}
            </>
          )
        }}
      />
      <p className="af-read" aria-live="polite">
        {view === 'work'
          ? 'Lines: modelled share in the labour force. Dots at right: share employed in UN Women surveys. The two measure different things.'
          : `UNICEF counts girls denied school since 2021. The rise between the two UNESCO counts is about ${short(c.rise_in_count)}. One year of age is about ${short(c.one_year_of_age)} girls, so the rise is about ${c.rise_as_share_of_one_year}% of one year group.`}
      </p>
      <Values head={['Year', 'Women in labour force %', 'Men in labour force %']} rows={years.map((yr) => [yr, data.labour.women[yr], data.labour.men[yr]])} note="ILO modelled estimates, ages 15 and over. UNESCO counted 2.2 million girls barred in 2025 and 2.4 million in 2026. UNICEF says more than 2.6 million since 2021." />
    </>
  )
}

const FIGURES = { deaths: Deaths, revisions: Revisions, appeals: Appeals, hunger: Hunger, recovery: Recovery, prices: Prices, returns: Returns, poppy: Poppy, disputes: Disputes, women: Women }

export default function AfghanFigure({ kind, n, title, data, children }: Props) {
  const Body = FIGURES[kind]
  const box = useRef<HTMLElement>(null)
  const [ready, setReady] = useState(false)
  const [waiting, setWaiting] = useState(false)

  useEffect(() => {
    setReady(true)
    const el = box.current
    // Only figures still below the screen are hidden and then drawn in. The rest stay as the server drew them.
    if (!el || matchMedia('(prefers-reduced-motion: reduce)').matches || el.getBoundingClientRect().top < innerHeight) return
    setWaiting(true)
    const seen = new IntersectionObserver(([e]) => {
      if (e?.isIntersecting) {
        setWaiting(false)
        seen.disconnect()
      }
    }, { rootMargin: '0px 0px -20% 0px' })
    seen.observe(el)
    return () => seen.disconnect()
  }, [])

  return (
    <figure ref={box} id={`figure-${n}`} className={`plate af${waiting ? ' af-wait' : ''}`}>
      <style>{CSS}</style>
      <p className="plate-label"><span>{title}</span></p>
      <div className="plate-area">
        <Body data={data} ready={ready} />
      </div>
      {children}
    </figure>
  )
}

const CSS = `
.af { --rec: #c9a362; --met: #94b3a2; --img: #bd8d91; --neu: #7b766b; }
@media (prefers-color-scheme: light) { .af { --rec: #8f6a1e; --met: #3f6f58; --img: #94545b; --neu: #77726a; } }
.af svg { display: block; width: 100%; height: auto; font: 12px var(--mono); }
.af .af-narrow { display: none; }
@media (max-width: 599px), (min-width: 768px) and (max-width: 859px) {
  .af .af-wide { display: none; }
  .af .af-narrow { display: block; max-width: 440px; margin-inline: auto; }
}
.af-buttons { display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 12px; }
.af-buttons button[aria-pressed='true'] { background: var(--text); color: var(--bg); border-color: var(--text); }
.af .af-control { grid-template-columns: minmax(0, 7rem) minmax(0, 1fr) minmax(0, 8.5rem); margin: 10px 0; }
@media (max-width: 599px) { .af .af-control { grid-template-columns: minmax(0, 1fr) auto; } .af .af-control label { grid-column: 1 / -1; } }
.af-control input { width: 100%; accent-color: var(--rec); }
.af-key { display: flex; flex-wrap: wrap; gap: 4px 16px; margin: 8px 0 0; font: var(--t-xs) / 1.5 var(--mono); color: var(--text-2); }
.af-key i { display: inline-block; width: 10px; height: 10px; margin-right: 6px; }
.af-read, .af-hint { margin: 10px 0 0; font-size: var(--t-sm); line-height: 1.5; min-height: 3em; }
.af-hint { min-height: 0; margin: 0 0 8px; color: var(--text-2); }
.af-notes { margin: 8px 0 0; padding-left: 1.4em; font: var(--t-xs) / 1.5 var(--mono); color: var(--text-2); }
.af-map { max-width: 620px; margin-inline: auto; }
.af-province { cursor: pointer; transition: fill-opacity 600ms; }
.af-values { margin-top: 12px; font-size: var(--t-xs); }
.af-values summary { cursor: pointer; font-family: var(--mono); color: var(--text-2); padding: 6px 0; }
.af-scroll { max-height: 320px; overflow: auto; }
.af .af-values table { display: table; width: 100%; font-size: var(--t-xs); margin: 0; }
.af .af-values th { width: auto; position: sticky; top: 0; background: var(--surface-1); }
.af .af-values td { padding-right: 10px; }
.af-ratios { list-style: none; margin: 0; padding: 0; }
.af-ratios li { border-top: 1px solid var(--rule); }
.af-ratios button { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 12rem) 3.6rem; gap: 12px; align-items: center; width: 100%; border: 0; text-align: left; padding: 7px 0; font-weight: 400; }
.af-ratios button:disabled { color: var(--text); }
.af-ratios button[aria-expanded='true'] > span:first-child { font-weight: 700; }
.af-ratios p { margin: 0 0 10px; font-size: var(--t-sm); color: var(--text-2); }
.af-ratio { display: block; height: 10px; background: var(--surface-2); }
.af-ratio i { display: block; height: 100%; background: var(--rec); }
.af-ratios b { font: 700 var(--t-xs) var(--mono); text-align: right; }
@media (max-width: 599px) {
  .af-ratios button { grid-template-columns: minmax(0, 1fr) 3.6rem; gap: 4px 8px; }
  .af-ratios .af-ratio { grid-column: 1 / -1; grid-row: 2; }
}
.af .draw { stroke-dasharray: 1; stroke-dashoffset: 0; transition: stroke-dashoffset 1600ms ease-in-out; }
.af .grow, .af .growx { transform-box: fill-box; transform-origin: bottom; transition: transform 800ms ease-out, x 500ms, y 500ms, width 500ms, height 500ms; }
.af .growx { transform-origin: left; }
.af i.growx { transform-box: border-box; }
.af .fade { transition: opacity 900ms 300ms, cx 500ms, cy 500ms; }
.af .move:not(.grow):not(.growx):not(.fade) { transition: cx 500ms, cy 500ms; }
.af-wait .draw { stroke-dashoffset: 1; transition: none; }
.af-wait .grow { transform: scaleY(0); transition: none; }
.af-wait .growx { transform: scaleX(0); transition: none; }
.af-wait .fade { opacity: 0; transition: none; }
@media (prefers-reduced-motion: reduce) { .af * { transition: none !important; } }
@media print {
  .af-buttons, .af-control { display: none; }
  .af .draw { stroke-dashoffset: 0; }
  .af .grow, .af .growx { transform: none; }
  .af .fade { opacity: 1; }
}
`
