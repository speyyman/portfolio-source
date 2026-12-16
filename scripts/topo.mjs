// Draws the contour lines behind the About page into public/topo.svg. Run: node scripts/topo.mjs
import { writeFileSync } from 'node:fs'

const W = 1600, H = 1200, CELL = 10, LEVELS = 16
let s = 7
const rand = () => (s = (s * 48271) % 2147483647) / 2147483647
// A handful of rounded hills and hollows make the height field.
const hills = Array.from({ length: 22 }, () => ({ x: rand() * W, y: rand() * H, r: 120 + rand() * 240, h: rand() * 2 - 0.8 }))
const height = (x, y) => hills.reduce((z, k) => z + k.h * Math.exp(-((x - k.x) ** 2 + (y - k.y) ** 2) / (k.r * k.r)), 0)

const nx = W / CELL, ny = H / CELL
const z = Array.from({ length: ny + 1 }, (_, j) => Array.from({ length: nx + 1 }, (_, i) => height(i * CELL, j * CELL)))
const flat = z.flat(), lo = Math.min(...flat), hi = Math.max(...flat)

let d = ''
for (let n = 1; n < LEVELS; n++) {
  const level = lo + ((hi - lo) * n) / LEVELS
  for (let j = 0; j < ny; j++)
    for (let i = 0; i < nx; i++) {
      const c = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]]
      const cuts = []
      for (let e = 0; e < 4; e++) {
        const [ax, ay] = c[e], [bx, by] = c[(e + 1) % 4]
        const a = z[ay][ax], b = z[by][bx]
        if (a < level === b < level) continue
        const t = (level - a) / (b - a)
        cuts.push(`${+((ax + (bx - ax) * t) * CELL).toFixed(1)} ${+((ay + (by - ay) * t) * CELL).toFixed(1)}`)
      }
      for (let k = 0; k + 1 < cuts.length; k += 2) d += `M${cuts[k]}L${cuts[k + 1]}`
    }
}
writeFileSync(new URL('../public/topo.svg', import.meta.url), `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMid slice"><path d="${d}" fill="none" stroke="#000" stroke-width="1.2" stroke-linecap="round"/></svg>\n`)
