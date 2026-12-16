import { useEffect, useRef, useState, type ReactNode } from 'react'
import { DEFAULTS, FERN_BARNSLEY, FERN_NAMES, FIGURE_SIZE, GOLDEN, LSYSTEM, posterPath, readoutFor, type FigureKind, type FigureState } from '../figures/specs'

export type LiveFigureSpec = { kind: FigureKind; alt: string; caption: string }

const TITLES: Record<FigureKind, string> = { fern: 'A fern from four maps', phyllotaxis: 'A head from one angle', lsystem: 'A bush from one rewrite' }

type Engine = typeof import('../figures/fourRules')
let engine: Promise<Engine> | undefined
const loadEngine = () => (engine ??= import('../figures/fourRules'))

function Range(props: { id: string; label: string; value: number; min: number; max: number; step: number; disabled: boolean; onChange: (v: number) => void; shown?: string }) {
  return (
    <div className="control">
      <label htmlFor={props.id}>
        {props.label}
      </label>
      <input
        id={props.id}
        type="range"
        min={props.min}
        max={props.max}
        step={props.step}
        value={props.value}
        disabled={props.disabled}
        onChange={(e) => props.onChange(Number(e.currentTarget.value))}
      />
      <output htmlFor={props.id}>
        {props.shown ?? props.value}
      </output>
    </div>
  )
}

function Preset({ children, onClick, disabled, active }: { children: ReactNode; onClick: () => void; disabled: boolean; active: boolean }) {
  return (
    <button type="button" onClick={onClick} disabled={disabled} aria-pressed={active}>
      {children}
    </button>
  )
}

const same = (a: FigureState, b: FigureState) => JSON.stringify(a) === JSON.stringify(b)

/**
 * A figure the reader can change: a plate drawn by plate-engine on the CPU,
 * with sliders for the one or two rules it is about. Before the engine loads
 * (or without JavaScript) it shows the same plate as a static image.
 */
export default function LiveFigure({ spec, n: plate }: { spec: LiveFigureSpec; n?: number }) {
  const { kind } = spec
  const [state, setState] = useState<FigureState>(DEFAULTS[kind])
  const [ready, setReady] = useState(false)
  const box = useRef<HTMLElement>(null)
  const canvas = useRef<HTMLCanvasElement>(null)
  const { w, h } = FIGURE_SIZE[kind]
  const id = `fig-${kind}`

  // Fetch the engine when the figure comes near the screen.
  useEffect(() => {
    const el = box.current
    if (!el) return
    let live = true
    const io = new IntersectionObserver(
      (entries) => {
        if (!entries.some((e) => e.isIntersecting)) return
        io.disconnect()
        void loadEngine().then(() => live && setReady(true))
      },
      { rootMargin: '600px 0px' },
    )
    io.observe(el)
    return () => {
      live = false
      io.disconnect()
    }
  }, [])

  // Redraw on every change. A change is one plate; nothing animates.
  useEffect(() => {
    if (!ready) return
    let live = true
    void loadEngine().then((m) => {
      const c = canvas.current
      if (!live || !c) return
      const img = m.draw(state)
      c.getContext('2d')?.putImageData(new ImageData(new Uint8ClampedArray(img.data), img.width, img.height), 0, 0)
    })
    return () => {
      live = false
    }
  }, [ready, state])

  const set = (next: FigureState) => setState(next)
  const off = !ready
  const readout = readoutFor(state)

  return (
    <figure ref={box} id={plate ? `figure-${plate}` : undefined} className="plate live" aria-labelledby={`${id}-caption`}>
      <p className="plate-label"><span>{TITLES[kind]}</span></p>
      <div className="plate-area">
      <div className="stage" style={{ aspectRatio: `${w} / ${h}` }}>
        <img src={posterPath(kind)} alt={spec.alt} width={w} height={h} loading="lazy" decoding="async" />
        <canvas ref={canvas} width={w} height={h} aria-hidden style={{ visibility: ready ? 'visible' : 'hidden' }} />
      </div>
      <div className="panel">
        <fieldset aria-describedby={`${id}-readout`}>
          <legend>Change the rule</legend>
          {state.kind === 'fern' &&
            FERN_NAMES.map((name, i) => (
              <Range
                key={name}
                id={`${id}-w${i}`}
                label={`${name} weight`}
                value={state.weights[i]!}
                min={0}
                max={100}
                step={1}
                disabled={off}
                onChange={(v) => set({ kind: 'fern', weights: state.weights.map((x, j) => (j === i ? v : x)) })}
              />
            ))}
          {state.kind === 'phyllotaxis' && (
            <Range
              id={`${id}-angle`}
              label="Turn per seed"
              value={Number(state.angle.toFixed(3))}
              min={130}
              max={145}
              step={0.001}
              disabled={off}
              shown={`${state.angle.toFixed(3)}°`}
              onChange={(v) => set({ kind: 'phyllotaxis', angle: Math.abs(v - GOLDEN) < 0.0006 ? GOLDEN : v })}
            />
          )}
          {state.kind === 'lsystem' && (
            <>
              <Range id={`${id}-n`} label="Rewrites" value={state.n} min={1} max={7} step={1} disabled={off} onChange={(v) => set({ ...state, n: v })} />
              <Range
                id={`${id}-angle`}
                label="Branch angle"
                value={state.angle}
                min={5}
                max={45}
                step={0.5}
                disabled={off}
                shown={`${state.angle}°`}
                onChange={(v) => set({ ...state, angle: v })}
              />
            </>
          )}
          <div className="buttons">
            {kind === 'fern' && (
              <>
                <Preset disabled={off} active={same(state, DEFAULTS.fern)} onClick={() => set({ kind: 'fern', weights: [...FERN_BARNSLEY] })}>
                  Barnsley’s 1 · 85 · 7 · 7
                </Preset>
                <Preset disabled={off} active={same(state, { kind: 'fern', weights: [25, 25, 25, 25] })} onClick={() => set({ kind: 'fern', weights: [25, 25, 25, 25] })}>
                  Equal weights
                </Preset>
              </>
            )}
            {kind === 'phyllotaxis' &&
              [
                { a: GOLDEN, t: 'Golden 137.508°' },
                { a: 137, t: '137°' },
                { a: 135, t: '135° (3/8)' },
                { a: 144, t: '144° (2/5)' },
              ].map((p) => (
                <Preset key={p.t} disabled={off} active={state.kind === 'phyllotaxis' && state.angle === p.a} onClick={() => set({ kind: 'phyllotaxis', angle: p.a })}>
                  {p.t}
                </Preset>
              ))}
            {kind === 'lsystem' && (
              <Preset disabled={off} active={same(state, DEFAULTS.lsystem)} onClick={() => set({ kind: 'lsystem', n: LSYSTEM.n, angle: LSYSTEM.angle })}>
                The book’s n = 7, 20°
              </Preset>
            )}
          </div>
        </fieldset>
        <dl id={`${id}-readout`} className="facts" aria-live="polite">
          {readout.map((r) => (
            <div key={r.k}>
              <dt>{r.k}</dt>
              <dd>{r.v}</dd>
            </div>
          ))}
        </dl>
      </div>
      </div>
      <figcaption id={`${id}-caption`}>{spec.caption}</figcaption>
    </figure>
  )
}
