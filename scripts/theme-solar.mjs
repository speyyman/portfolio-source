// Recolours the study's charts for the dark theme. Only colours change; the data, shapes
// and line styles are the study's own. vendor-solar.mjs runs this after copying.
//   node scripts/theme-solar.mjs
import { readFileSync, readdirSync, writeFileSync } from 'node:fs'
import { join, resolve } from 'node:path'

const colours = {
  '#ece4d0': '#131923', // background
  '#d3c9b0': '#2b3545', // grid
  '#0c1611': '#e7ecf2', // ink
  '#3d4a42': '#a9b4c2', // secondary text
  '#c2410c': '#5cc8b8', // the boosted trees
  '#2f5e3c': '#f2c14e', // smart persistence
  '#6b5a2e': '#f0808f', // physical model
}

const dir = resolve('public', 'research', 'solar-two-sites')
for (const f of readdirSync(dir).filter((f) => f.endsWith('.svg'))) {
  const path = join(dir, f)
  writeFileSync(path, readFileSync(path, 'utf8').replace(/#[0-9a-f]{6}\b/gi, (c) => colours[c.toLowerCase()] ?? c))
}
