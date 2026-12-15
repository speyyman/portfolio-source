// Every number quoted in the essay "Four rules and a fern" (src/content/pieces), computed
// by the same code the page's live figures run. Prints JSON.
//   npx tsx scripts/four-rules-numbers.ts
import { FERN_MAPS, FERN_POINTS, SEEDS, fern, lsystem } from '../src/figures/fourRules'
import { FERN_BARNSLEY, GOLDEN, LSYSTEM } from '../src/figures/specs'

// Area kept by each map: the absolute determinant of its matrix.
const dets = FERN_MAPS.map((m) => Math.abs(m.a * m.d - m.b * m.c))
const areaShare = dets.map((d) => d / dets.reduce((a, b) => a + b, 0))

// Where the ink goes: share of plotted points that land in the upper half of the plate.
const upper = (weights: number[]) => {
  const { lum } = fern(weights)
  const w = 240
  const h = 300
  let top = 0
  let all = 0
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      if (lum[y * w + x]! <= 0) continue
      all++
      if (y < h / 2) top++
    }
  return { inkedCells: all, upperHalfShare: top / all }
}

// Golden angle as a share of a turn, and its continued-fraction convergents.
const share = GOLDEN / 360
const convergents: string[] = []
{
  let x = share
  const a: number[] = []
  for (let i = 0; i < 9; i++) {
    const n = Math.floor(x)
    a.push(n)
    x = 1 / (x - n)
  }
  for (let k = 1; k <= a.length; k++) {
    let p = 1
    let q = 0
    for (let i = k - 1; i >= 0; i--) [p, q] = [a[i]! * p + q, p]
    convergents.push(`${p}/${q}`)
  }
}

const growth = Array.from({ length: LSYSTEM.n }, (_, i) => {
  const r = lsystem(i + 1, LSYSTEM.angle)
  return { n: i + 1, symbols: r.length, segments: r.segments }
})

console.log(
  JSON.stringify(
    {
      fern: {
        points: FERN_POINTS,
        weights: FERN_BARNSLEY,
        determinants: dets.map((d) => +d.toFixed(4)),
        areaProportionalShare: areaShare.map((s) => +s.toFixed(3)),
        barnsley: upper([...FERN_BARNSLEY]),
        equal: upper([25, 25, 25, 25]),
        // Chance that ten steps in a row all pick the frond map, which the tip needs.
        tenFrondsInARow: { barnsley: +(0.85 ** 10).toFixed(3), equal: +(0.25 ** 10).toExponential(2) },
        // How far a starting point can still be from the fern after 20 steps, at most (the frond map shrinks least).
        frondScale: +Math.hypot(0.85, 0.04).toFixed(4),
        after20Steps: +(Math.hypot(0.85, 0.04) ** 20).toFixed(3),
      },
      // plate-engine's phyllotaxis loop runs i = 1 .. count − 1.
      phyllotaxis: { goldenDeg: +GOLDEN.toFixed(4), shareOfTurn: +share.toFixed(6), convergents, seedsDrawn: SEEDS - 1 },
      lsystem: growth,
    },
    null,
    2,
  ),
)
