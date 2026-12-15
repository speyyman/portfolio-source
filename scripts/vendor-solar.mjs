// Copy the solar study's site figures and its PDF into public/research/solar-two-sites/,
// so the paper page and the essay serve them from this site.
//
// Usage (from the site folder):
//   node scripts/vendor-solar.mjs <path-to-solar-two-sites-checkout>
// It copies figures/site/*.svg and paper/solar-two-sites-v1.pdf as they are (run the
// study's pipeline and `make paper` there first), recolours the figures for the dark theme
// (theme-solar.mjs) and writes VENDORED.txt with the commit.
import { execFileSync } from 'node:child_process'
import { copyFileSync, mkdirSync, readdirSync, rmSync, writeFileSync } from 'node:fs'
import { join, resolve } from 'node:path'

const repo = process.argv[2]
if (!repo) {
  console.error('usage: node scripts/vendor-solar.mjs <path-to-solar-two-sites-checkout>')
  process.exit(1)
}
const root = resolve(repo)
const out = resolve('public', 'research', 'solar-two-sites')
rmSync(out, { recursive: true, force: true })
mkdirSync(out, { recursive: true })

const figures = join(root, 'figures', 'site')
for (const f of readdirSync(figures).filter((f) => f.endsWith('.svg'))) copyFileSync(join(figures, f), join(out, f))
copyFileSync(join(root, 'paper', 'solar-two-sites-v1.pdf'), join(out, 'solar-two-sites-v1.pdf'))

execFileSync(process.execPath, [resolve('scripts', 'theme-solar.mjs')])

const commit = execFileSync('git', ['-C', root, 'rev-parse', 'HEAD']).toString().trim()
writeFileSync(
  join(out, 'VENDORED.txt'),
  `Figures and PDF from github.com/speyyman/solar-two-sites at ${commit}.\nFigure colours are mapped by scripts/theme-solar.mjs. Do not edit; rerun scripts/vendor-solar.mjs.\n`,
)
console.log(`vendored solar-two-sites ${commit.slice(0, 7)} into ${out}`)
