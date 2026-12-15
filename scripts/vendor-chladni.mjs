// Copy the chladni library and the rendered film "Sound, made visible" into this site.
//
// Usage (from the site folder):
//   node scripts/vendor-chladni.mjs <path-to-chladni-checkout>
// Build the library there first (`npm run build -w chladni`) and render the film (`npm run film`).
// - packages/chladni/dist/*.js and *.d.ts  ->  src/vendor/chladni/   (the essay's live figures import it)
// - film/out: landscape WebM and MP4, portrait MP4, poster (WebP), captions  ->  public/media/sound-made-visible/
// Writes VENDORED.txt in both places with the commit and the SHA-256 of each file.
import { createHash } from 'node:crypto'
import { execFileSync } from 'node:child_process'
import { copyFileSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs'
import { join, resolve } from 'node:path'

const repo = process.argv[2]
if (!repo) {
  console.error('usage: node scripts/vendor-chladni.mjs <path-to-chladni-checkout>')
  process.exit(1)
}
const root = resolve(repo)
const commit = execFileSync('git', ['-C', root, 'log', '-1', '--format=%H', '--', '.']).toString().trim()
const sum = (f) => createHash('sha256').update(readFileSync(f)).digest('hex')

function copy(from, to, files, note) {
  rmSync(to, { recursive: true, force: true })
  mkdirSync(to, { recursive: true })
  const sums = files.map((f) => {
    copyFileSync(join(from, f), join(to, f))
    return `${sum(join(to, f))}  ${f}`
  })
  writeFileSync(join(to, 'VENDORED.txt'), `${note} (source commit ${commit}).\nDo not edit; rerun scripts/vendor-chladni.mjs.\n\n${sums.join('\n')}\n`)
}

const lib = join(root, 'packages', 'chladni', 'dist')
copy(
  lib,
  resolve('src', 'vendor', 'chladni'),
  readdirSync(lib).filter((f) => f.endsWith('.js') || (f.endsWith('.d.ts') && !f.endsWith('.d.ts.map'))),
  'Built library from projects/chladni/packages/chladni, MIT licence',
)
copy(
  join(root, 'film', 'out'),
  resolve('public', 'media', 'sound-made-visible'),
  [
    'sound-made-visible-1920x1080.webm',
    'sound-made-visible-1920x1080.mp4',
    'sound-made-visible-1080x1920.mp4',
    'sound-made-visible-1920x1080-poster.webp',
    'sound-made-visible.en.vtt',
  ],
  'Rendered film from projects/chladni/film, CC BY 4.0',
)
console.log(`vendored chladni ${commit.slice(0, 7)}`)
