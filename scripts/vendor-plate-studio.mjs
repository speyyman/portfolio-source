// Copy a production build of Plate Studio into public/lab/plate-studio/, so it is served
// at /lab/plate-studio/ the moment this site deploys, independent of the plate-engine repo.
//
// Usage (from the site folder):
//   node scripts/vendor-plate-studio.mjs <path-to-plate-engine-checkout>
// It runs `npm run build -w plate-studio` there, then replaces public/lab/plate-studio/
// with apps/studio/dist and writes VENDORED.txt with the source commit.
// The Studio build uses a relative base, so it works at any path.
import { execFileSync, execSync } from 'node:child_process'
import { cpSync, existsSync, rmSync, writeFileSync } from 'node:fs'
import { join, resolve } from 'node:path'

const repo = process.argv[2]
if (!repo) {
  console.error('usage: node scripts/vendor-plate-studio.mjs <path-to-plate-engine-checkout>')
  process.exit(1)
}
const root = resolve(repo)

execSync('npm run build -w plate-studio', { cwd: root, stdio: 'inherit' })
const dist = join(root, 'apps', 'studio', 'dist')
if (!existsSync(join(dist, 'index.html'))) throw new Error(`no build at ${dist}`)
const out = resolve('public', 'lab', 'plate-studio')
rmSync(out, { recursive: true, force: true })
cpSync(dist, out, { recursive: true })
const commit = execFileSync('git', ['-C', root, 'rev-parse', 'HEAD']).toString().trim()
writeFileSync(join(out, 'VENDORED.txt'), `Plate Studio, built from github.com/speyyman/plate-engine at ${commit}.\nDo not edit; rerun scripts/vendor-plate-studio.mjs.\n`)
console.log(`vendored Plate Studio ${commit.slice(0, 7)} into ${out}`)
