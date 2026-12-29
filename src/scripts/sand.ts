// The sand on the home page. A script in the page has already picked a pitch and put its picture in place.
// First opening of a visit: loose sand settles into the pattern. `settling` is set in the page head, so the picture is never seen first.
// The pitch in the caption is a button: it strikes the plate and drives it at the next pitch.
// At rest nothing runs. With reduced motion a new pitch shows its pattern at once.
import { Sand } from '../vendor/chladni/index.js'
import { label, PITCHES } from './pitches'

const SETTLE = 2800
const STEP = 1000 / 120
/** How hard the plate shakes at first. Grains only rest where it is truly still, then the shaking dies away. */
const FULL = 2.2
/** A new pitch starts with a strike that throws every grain, for this many steps. */
const STRIKE = 46

const landing = document.querySelector<HTMLElement>('.landing')!
const root = document.documentElement
const picture = document.querySelector<HTMLElement>('.landing .sand')!
const pitch = document.querySelector<HTMLButtonElement>('.landing .pitch')!
const still = matchMedia('(prefers-reduced-motion: reduce)')
const dark = matchMedia('(prefers-color-scheme: dark)')

const canvas = document.createElement('canvas')
canvas.className = 'loose-sand'
canvas.setAttribute('aria-hidden', 'true')
const g = canvas.getContext('2d')!

/** Where the square plate is on the screen, in CSS pixels. It is centred in its box: whole on a narrow window, filling the box and cropped on a wide one. */
function plateBox() {
  const box = picture.getBoundingClientRect()
  const fill = getComputedStyle(picture.querySelector('img')!).objectFit === 'cover'
  const size = (fill ? Math.max : Math.min)(box.width, box.height)
  return { size, left: box.left + (box.width - size) / 2, top: box.top + (box.height - size) / 2 }
}

let widths = new Float32Array()

/** Draw every grain. x and y run from -1 to 1 over the plate. */
function draw(x: Float32Array, y: Float32Array, alpha = 1) {
  const d = Math.min(devicePixelRatio || 1, 2)
  const w = Math.round(innerWidth * d)
  const h = Math.round(innerHeight * d)
  if (canvas.width !== w || canvas.height !== h) [canvas.width, canvas.height] = [w, h]
  else g.clearRect(0, 0, w, h)
  const box = plateBox()
  const half = (box.size / 2) * d
  const left = box.left * d + half
  const top = box.top * d + half
  const dot = Math.max(0.5, (1.55 * box.size) / 1116) * d
  g.fillStyle = dark.matches ? '#eceeec' : '#0f1112'
  g.globalAlpha = alpha
  // The sand stays in its own part of the page, never over the words.
  const part = picture.getBoundingClientRect()
  const [x0, y0, x1, y1] = [part.left * d, part.top * d, part.right * d, part.bottom * d]
  for (let i = 0; i < x.length; i++) {
    const u = x[i]!
    const v = y[i]!
    if (u < -1 || u > 1 || v < -1 || v > 1) continue
    const s = dot * widths[i]!
    const px = left + u * half - s / 2
    const py = top + v * half - s / 2
    if (px < x0 || py < y0 || px + s > x1 || py + s > y1) continue
    g.fillRect(px, py, s, s)
  }
}

let at = Number(landing.dataset.at)

/** The grains at rest in the opening pattern: two 16-bit numbers each, x and y over the width of the plate. */
let resting: Promise<{ x: Float32Array; y: Float32Array }> | undefined
const loadGrains = () =>
  (resting ??= fetch(`/art/${PITCHES[at]}.bin`).then(async (res) => {
    if (!res.ok) throw new Error('no sand')
    const raw = new Uint16Array(await res.arrayBuffer())
    const n = raw.length / 2
    widths = Float32Array.from({ length: n }, () => 0.72 + Math.random() * 0.6)
    return {
      x: Float32Array.from({ length: n }, (_, i) => raw[i * 2]! / 32767.5 - 1),
      y: Float32Array.from({ length: n }, (_, i) => raw[i * 2 + 1]! / 32767.5 - 1),
    }
  }))

const show = () => root.classList.remove('settling')

async function settle() {
  if (!picture.offsetWidth) return show()
  const rest = await loadGrains()
  const n = rest.x.length
  // How far each grain starts from its place, and when it sets off.
  const far = Float32Array.from({ length: n }, () => 0.15 * Math.sqrt(-2 * Math.log(1 - Math.random())))
  const way = Float32Array.from({ length: n }, () => Math.random() * 2 * Math.PI)
  const wait = Float32Array.from({ length: n }, () => Math.random() * 0.3)
  const x = new Float32Array(n)
  const y = new Float32Array(n)
  if (!root.classList.contains('settling')) return
  picture.after(canvas)
  await new Promise<void>((done) => {
    let start = 0
    const frame = (now: number) => {
      start ||= now
      const t = Math.min(1, (now - start) / SETTLE)
      for (let i = 0; i < n; i++) {
        const off = (1 - Math.min(1, Math.max(0, (t - wait[i]!) / 0.68))) ** 3
        const hop = off * 0.024
        x[i] = rest.x[i]! + far[i]! * Math.cos(way[i]!) * off + (Math.random() - 0.5) * hop
        y[i] = rest.y[i]! + far[i]! * Math.sin(way[i]!) * off + (Math.random() - 0.5) * hop
      }
      draw(x, y, Math.min(1, t * 8))
      if (t < 1) requestAnimationFrame(frame)
      else done()
    }
    requestAnimationFrame(frame)
  })
  show()
  canvas.classList.add('done')
  await new Promise((done) => setTimeout(done, 420))
  canvas.remove()
  canvas.classList.remove('done')
}

const settled = root.classList.contains('settling') ? settle().catch(show) : Promise.resolve()

/** The plate and its loose sand, made the first time someone changes the pitch. */
async function makePlate() {
  const worker = new Worker(new URL('./plate.worker.ts', import.meta.url), { type: 'module' })
  const answer = new Promise<{ size: number; plates: Float32Array[] }>((done, fail) => {
    worker.onmessage = (e) => done(e.data)
    worker.onerror = () => fail(new Error('no plate'))
  })
  worker.postMessage(PITCHES)
  const [{ size, plates }, rest] = await Promise.all([answer, loadGrains(), settled])
  worker.terminate()

  const sand = new Sand({ count: rest.x.length, seed: 1 })
  sand.x.set(rest.x)
  sand.y.set(rest.y)
  /** How hard each spot of the plate shakes now, from FULL down to nothing. */
  const shake = new Float32Array(size * size)
  const field = { size, values: new Float32Array(size * size) }

  let strike = 0
  const step = () => {
    if (strike > 0) {
      strike--
      field.values.fill(1)
      sand.step(field, { scale: 1, jump: 0.08, creep: 0 })
      return
    }
    const plate = plates[at]!
    for (let i = 0; i < shake.length; i++) {
      field.values[i] = plate[i]! * shake[i]!
      shake[i]! *= 0.985
    }
    sand.step(field, { scale: 1, threshold: 0.04, jump: 0.04, creep: 0 })
  }

  // Real grains pile up beside a line as well as on it. A grain that has moved lies a little off, always by the same amount.
  const n = rest.x.length
  const lie = Float32Array.from({ length: n * 2 }, () => 0.0065 * Math.sqrt(-2 * Math.log(1 - Math.random())) * Math.cos(2 * Math.PI * Math.random()))
  const x = new Float32Array(n)
  const y = new Float32Array(n)
  const paint = () => {
    for (let i = 0; i < n; i++) {
      const moved = sand.x[i] !== rest.x[i] ? 1 : 0
      x[i] = sand.x[i]! + lie[i * 2]! * moved
      y[i] = sand.y[i]! + lie[i * 2 + 1]! * moved
    }
    draw(x, y)
  }

  let raf = 0
  let last = 0
  const frame = (now: number) => {
    let steps = Math.min(4, Math.round((now - last) / STEP))
    if (steps > 0) last = now
    while (steps-- > 0) step()
    paint()
    raf = strike > 0 || shake.some((v) => v > 0.03) ? requestAnimationFrame(frame) : 0
  }
  const run = () => {
    if (!canvas.isConnected) picture.after(canvas)
    root.classList.add('driven')
    if (raf) return
    last = performance.now() - STEP
    raf = requestAnimationFrame(frame)
  }
  const redraw = () => canvas.isConnected && !raf && paint()
  addEventListener('resize', redraw)
  dark.addEventListener('change', redraw)

  return {
    next() {
      at = (at + 1) % PITCHES.length
      pitch.textContent = label(PITCHES[at]!)
      try {
        localStorage.pitch = at
      } catch {}
      strike = STRIKE
      shake.fill(FULL)
      if (still.matches) {
        while (strike > 0 || shake[0]! > 0.03) step()
        shake.fill(0)
        if (!canvas.isConnected) picture.after(canvas)
        root.classList.add('driven')
        paint()
      } else run()
    },
  }
}

let plate: ReturnType<typeof makePlate> | undefined
pitch.addEventListener('click', () => {
  plate ??= makePlate()
  plate.then((p) => p.next()).catch(() => {})
})
pitch.disabled = false

// The browser may bring the page back as it was left. The sand is hidden on the way out, so it still opens on a new pattern.
addEventListener('pagehide', (e) => e.persisted && root.classList.add('away'))
addEventListener('pageshow', (e) => e.persisted && location.reload())
