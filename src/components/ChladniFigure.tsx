import { useEffect, useRef, useState } from 'react'
import { CHLADNI_OPENING, CHLADNI_PX, CHLADNI_SETTLE, chladniPosterPath, toHz, toPos, type ChladniSpec } from '../figures/chladniSpecs'

type Engine = typeof import('../figures/chladni')
type BenchT = InstanceType<Engine['Bench']>
let engine: Promise<Engine> | undefined
const loadEngine = () => (engine ??= import('../figures/chladni'))

const count = (n: number, one: string, many: string) => `${n} ${n === 1 ? one : many}`
/** "1,2" → "1 diameter, 2 circles". */
const discLabel = (ns: string) => {
  const [n, s] = ns.split(',').map(Number)
  return `${count(n!, 'diameter', 'diameters')}, ${count(s!, 'circle', 'circles')}`
}

const fmt = (hz: number) => `${hz < 100 ? hz.toFixed(1) : hz.toFixed(0)} Hz`

type Readout = { hz: string; nearest: string; mode: string; motion: string }

/**
 * A steel plate the reader can drive: a frequency slider, buttons to step
 * between resonances, and sand that finds the still lines. The simulation
 * loads when the figure nears the screen; before that (and without
 * JavaScript) the figure shows the same plate as a static image. With reduced
 * motion nothing animates: each change settles the sand at once.
 */
export default function ChladniFigure({ spec, n: plate }: { spec: ChladniSpec; n?: number }) {
  const box = useRef<HTMLElement>(null)
  const canvas = useRef<HTMLCanvasElement>(null)
  const bench = useRef<BenchT | null>(null)
  const paintRef = useRef<Engine['paint'] | null>(null)
  const [ready, setReady] = useState(false)
  const [pos, setPos] = useState(() => Math.round(toPos(parseFloat(CHLADNI_OPENING[spec.shape].hz))))
  const [readout, setReadout] = useState<Readout>(CHLADNI_OPENING[spec.shape])
  const id = `fig-plate-${spec.shape}`

  const reduced = () => typeof matchMedia !== 'undefined' && matchMedia('(prefers-reduced-motion: reduce)').matches

  const draw = () => {
    const b = bench.current
    const c = canvas.current?.getContext('2d')
    if (!b || !c || !paintRef.current) return
    c.putImageData(new ImageData(paintRef.current(b), CHLADNI_PX, CHLADNI_PX), 0, 0)
  }

  const update = () => {
    const b = bench.current
    if (!b) return
    const near = b.nearest(b.hz)!
    const on = Math.abs(Math.log(near.hz / b.hz)) < 0.004
    const s = b.strength
    setReadout({
      hz: fmt(b.hz),
      nearest: fmt(near.hz),
      mode: on ? (b.shape === 'circle' ? discLabel(near.label) : `Ω ${near.omega.toFixed(2)}`) : 'between resonances',
      motion: s < 0.05 ? 'too weak to throw sand' : s.toFixed(2),
    })
    setPos(Math.round(toPos(b.hz)))
  }

  const setHz = (hz: number) => {
    const b = bench.current
    if (!b) return
    b.setHz(hz)
    if (reduced()) b.step(CHLADNI_SETTLE)
    update()
    draw()
  }

  // Build the plate when the figure comes near the screen.
  useEffect(() => {
    const el = box.current
    if (!el) return
    let live = true
    const io = new IntersectionObserver(
      (entries) => {
        if (!entries.some((e) => e.isIntersecting)) return
        io.disconnect()
        void loadEngine().then((m) => {
          if (!live) return
          bench.current = m.makeBench(spec.shape)
          paintRef.current = m.paint
          bench.current.step(CHLADNI_SETTLE)
          setReady(true)
          update()
          draw()
        })
      },
      { rootMargin: '300px 0px' },
    )
    io.observe(el)
    return () => {
      live = false
      io.disconnect()
    }
  }, [])

  // Let the sand move while the figure is on screen, unless motion is reduced.
  useEffect(() => {
    if (!ready || reduced()) return
    const el = box.current!
    let visible = false
    let raf = 0
    const tick = () => {
      if (visible && !document.hidden && bench.current) {
        bench.current.step(2)
        draw()
      }
      raf = requestAnimationFrame(tick)
    }
    const io = new IntersectionObserver((e) => (visible = e.some((x) => x.isIntersecting)))
    io.observe(el)
    raf = requestAnimationFrame(tick)
    return () => {
      cancelAnimationFrame(raf)
      io.disconnect()
    }
  }, [ready])

  const step = (dir: 1 | -1) => {
    const b = bench.current
    if (!b) return
    const list = b.resonances
    const next = dir > 0 ? list.find((r) => r.hz > b.hz * 1.001) : [...list].reverse().find((r) => r.hz < b.hz * 0.999)
    if (next) setHz(next.hz)
  }

  const off = !ready
  return (
    <figure ref={box} id={plate ? `figure-${plate}` : undefined} className="plate live" aria-labelledby={`${id}-caption`}>
      <p className="plate-label"><span>{spec.shape === 'disc' ? 'A driven steel disc' : 'A driven square plate'}</span></p>
      <div className="plate-area">
      <div className="stage" style={{ aspectRatio: '1' }}>
        <img src={chladniPosterPath(spec.shape)} alt={spec.alt} width={CHLADNI_PX} height={CHLADNI_PX} loading="lazy" decoding="async" />
        <canvas ref={canvas} width={CHLADNI_PX} height={CHLADNI_PX} aria-hidden style={{ visibility: ready ? 'visible' : 'hidden' }} />
      </div>
      <div className="panel">
        <fieldset aria-describedby={`${id}-readout`}>
          <legend>Drive the plate</legend>
          <div className="control">
            <label htmlFor={`${id}-hz`}>Frequency</label>
            <input
              id={`${id}-hz`}
              type="range"
              min={0}
              max={1000}
              step={1}
              value={pos}
              disabled={off}
              aria-valuetext={readout.hz}
              onChange={(e) => setHz(toHz(Number(e.currentTarget.value)))}
            />
            <output htmlFor={`${id}-hz`}>{readout.hz}</output>
          </div>
          <div className="buttons">
            <button type="button" disabled={off} onClick={() => step(-1)}>
              ← Previous resonance
            </button>
            <button type="button" disabled={off} onClick={() => step(1)}>
              Next resonance →
            </button>
            <button
              type="button"
              disabled={off}
              onClick={() => {
                bench.current?.sand.scatter()
                if (reduced()) bench.current?.step(CHLADNI_SETTLE)
                draw()
              }}
            >
              Scatter sand
            </button>
          </div>
        </fieldset>
        <dl id={`${id}-readout`} className="facts" aria-live="polite">
          {(
            [
              ['Nearest resonance', readout.nearest],
              ['Mode', readout.mode],
              ['Plate motion', readout.motion],
            ] as const
          ).map(([k, v]) => (
            <div key={k}>
              <dt>{k}</dt>
              <dd>{v}</dd>
            </div>
          ))}
        </dl>
      </div>
      </div>
      <figcaption id={`${id}-caption`}>{spec.caption}</figcaption>
    </figure>
  )
}
