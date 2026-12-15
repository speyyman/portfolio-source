// Every number quoted in "Sound, made visible" (src/content/pieces), computed by the same chladni
// library the page's figures run (vendored in src/vendor/chladni). Prints JSON.
//   npx tsx scripts/sound-numbers.ts
import { Bench, DEMO_DISC, DEMO_SQUARE, circleModes, nodalCircles, squareModes } from '../src/vendor/chladni/index.js'

const sq = new Bench({ shape: 'square', grains: 10 })
const disc = new Bench({ shape: 'circle', grains: 10 })
const square = squareModes({ terms: 16 })
const circle = circleModes({ maxN: 6, maxLambda: 9 })
const r = (v: number, d = 1) => +v.toFixed(d)

console.log(
  JSON.stringify(
    {
      plates: { squareSideM: DEMO_SQUARE.a, discRadiusM: DEMO_DISC.a, thicknessM: DEMO_SQUARE.h },
      square: {
        resonancesBelow1600Hz: sq.resonances.length,
        first: sq.resonances.slice(0, 8).map((x) => ({ hz: r(x.hz), omega: r(x.omega, 3), label: x.label })),
        sixLowestOmega: square.slice(0, 6).map((m) => r(m.omega, 3)),
      },
      disc: {
        resonancesBelow1600Hz: disc.resonances.length,
        first: disc.resonances.slice(0, 8).map((x) => ({ hz: r(x.hz), omega: r(x.omega, 3), ns: x.label })),
        firstRingRadius: r(nodalCircles(circle.find((m) => m.n === 0 && m.s === 1)!)[0]!, 3),
      },
      defaults: { square: r(sq.resonances[1]!.hz), disc: r(disc.resonances[3]!.hz), discMode: disc.resonances[3]!.label },
    },
    null,
    2,
  ),
)
