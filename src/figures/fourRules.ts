/**
 * The live figures for "Four rules and a fern": each turns a few numbers into a
 * plate, drawn on the CPU with plate-engine and dithered into the site's three
 * tones. No WebGL and no animation, so they behave the same with reduced motion,
 * without a GPU, and at build time (where they draw the static posters).
 */
import { ditherPlate, encodePNG, generate, mulberry32, type RGBAImage } from 'plate-engine'
import { DEFAULTS, FIGURE_SIZE, expand, probabilities, type FigureKind, type FigureState } from './specs'

// ------------------------------------------------------------------ fern

/** Barnsley's four maps: x' = a x + b y + e, y' = c x + d y + f. */
export const FERN_MAPS = [
  { name: 'Stem', a: 0, b: 0, c: 0, d: 0.16, e: 0, f: 0 },
  { name: 'Frond', a: 0.85, b: 0.04, c: -0.04, d: 0.85, e: 0, f: 1.6 },
  { name: 'Left leaflet', a: 0.2, b: -0.26, c: 0.23, d: 0.22, e: 0, f: 1.6 },
  { name: 'Right leaflet', a: -0.15, b: 0.28, c: 0.26, d: 0.24, e: 0, f: 0.44 },
] as const

/** Points plotted for every version of the figure, so only the weights change. */
export const FERN_POINTS = 60_000

export type FernResult = { lum: Float32Array; probabilities: number[]; counts: number[] }

/**
 * The chaos game with any four weights (normalised to probabilities). A weight
 * of zero removes that map entirely.
 */
export function fern(weights: readonly number[], w = FIGURE_SIZE.fern.w, h = FIGURE_SIZE.fern.h, points = FERN_POINTS): FernResult {
  const p = probabilities(weights)
  const cum: number[] = []
  p.reduce((a, q, i) => (cum[i] = a + q), 0)
  const counts = [0, 0, 0, 0]
  const hits = new Float32Array(w * h)
  const lum = new Float32Array(w * h)
  if (cum[3]! <= 0) return { lum, probabilities: p, counts }
  const rand = mulberry32(7)
  // The fern's attractor lies in about -2.2..2.7 by 0..10; fit it with a margin.
  const s = Math.min(w / 5.6, h / 10.6)
  const ox = w * 0.5 - 0.24 * s
  const oy = h - 0.3 * s
  let x = 0
  let y = 0
  for (let i = 0; i < points + 20; i++) {
    const r = rand()
    let k = 0
    while (k < 3 && r >= cum[k]!) k++
    const m = FERN_MAPS[k]!
    const nx = m.a * x + m.b * y + m.e
    y = m.c * x + m.d * y + m.f
    x = nx
    // Skip the first few points, which have not yet reached the fern.
    if (i < 20) continue
    counts[k]!++
    const px = Math.floor(ox + x * s)
    const py = Math.floor(oy - y * s)
    if (px >= 0 && px < w && py >= 0 && py < h) hits[py * w + px]!++
  }
  let max = 0
  for (const v of hits) max = Math.max(max, v)
  const lmax = Math.log(1 + max)
  for (let i = 0; i < hits.length; i++) lum[i] = hits[i]! > 0 ? Math.min(1, Math.pow(Math.log(1 + hits[i]!) / lmax, 0.55) * 1.15) : 0
  return { lum, probabilities: p, counts }
}

// ------------------------------------------------------------------ phyllotaxis

/** plate-engine's default count. Its loop runs i = 1 .. count − 1, so the head shows 619 seeds. */
export const SEEDS = 620

export function sunflower(angleDeg: number, w = FIGURE_SIZE.phyllotaxis.w, h = FIGURE_SIZE.phyllotaxis.h): Float32Array {
  return generate('phyllotaxis', w, h, { seed: 7, params: { angle: angleDeg, count: SEEDS } })
}

// ------------------------------------------------------------------ L-system

export type LResult = { lum: Float32Array; length: number; segments: number }

export function lsystem(n: number, angleDeg: number, w = FIGURE_SIZE.lsystem.w, h = FIGURE_SIZE.lsystem.h): LResult {
  const s = expand(n)
  // Walk once to find the extent, then again to draw it fitted to the plate.
  const segs: number[] = []
  const turn = (angleDeg * Math.PI) / 180
  let x = 0
  let y = 0
  let a = Math.PI / 2
  const stack: [number, number, number][] = []
  for (const c of s) {
    if (c === 'F') {
      const nx = x + Math.cos(a)
      const ny = y + Math.sin(a)
      segs.push(x, y, nx, ny)
      x = nx
      y = ny
    } else if (c === '+') a += turn
    else if (c === '-') a -= turn
    else if (c === '[') stack.push([x, y, a])
    else if (c === ']') [x, y, a] = stack.pop()!
  }
  let minX = 0
  let maxX = 0
  let maxY = 1
  for (let i = 0; i < segs.length; i += 2) {
    minX = Math.min(minX, segs[i]!)
    maxX = Math.max(maxX, segs[i]!)
    maxY = Math.max(maxY, segs[i + 1]!)
  }
  const pad = 8
  const scale = Math.min((w - 2 * pad) / Math.max(1, maxX - minX), (h - 2 * pad) / maxY)
  const ox = (w - (maxX - minX) * scale) / 2 - minX * scale
  const oy = h - pad
  const lum = new Float32Array(w * h)
  // Faint ground line, then the plant in bone.
  for (let px = 0; px < w; px++) lum[(h - pad) * w + px] = 0.45
  for (let i = 0; i < segs.length; i += 4) {
    line(lum, w, h, ox + segs[i]! * scale, oy - segs[i + 1]! * scale, ox + segs[i + 2]! * scale, oy - segs[i + 3]! * scale)
  }
  return { lum, length: s.length, segments: segs.length / 4 }
}

function line(buf: Float32Array, w: number, h: number, x0: number, y0: number, x1: number, y1: number) {
  const steps = Math.max(1, Math.ceil(Math.hypot(x1 - x0, y1 - y0) * 1.5))
  for (let i = 0; i <= steps; i++) {
    const px = Math.round(x0 + ((x1 - x0) * i) / steps)
    const py = Math.round(y0 + ((y1 - y0) * i) / steps)
    if (px >= 0 && px < w && py >= 0 && py < h) buf[py * w + px] = 1
  }
}

// ------------------------------------------------------------------ plates

/** Draw a figure in any state, in three tones. */
export function draw(state: FigureState): RGBAImage {
  const { w, h } = FIGURE_SIZE[state.kind]
  const lum = state.kind === 'fern' ? fern(state.weights).lum : state.kind === 'phyllotaxis' ? sunflower(state.angle) : lsystem(state.n, state.angle).lum
  // Dark, rule and text tones of the site theme.
  return ditherPlate(lum, w, h, { palette: [[10, 13, 18], [68, 81, 106], [231, 236, 242]] })
}

/** Build time: the default state of every figure as a PNG, the page's static frame. */
export async function posterPNGs(): Promise<Record<FigureKind, Uint8Array>> {
  const out = {} as Record<FigureKind, Uint8Array>
  for (const kind of Object.keys(DEFAULTS) as FigureKind[]) out[kind] = await encodePNG(draw(DEFAULTS[kind]))
  return out
}
