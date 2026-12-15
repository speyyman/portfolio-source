// Copy the rendered film "Engravings, drawn live" into public/media/engravings-drawn-live/,
// so its Media page serves the video, poster and captions from this site.
//
// Usage (from the site folder):
//   node scripts/vendor-engravings.mjs <path-to-engravings-film-checkout>
// Render there first (`npm run render`, which writes out/). Copies the landscape WebM
// and MP4, the portrait MP4, the poster and the captions as they are, and writes
// VENDORED.txt with the commit and the SHA-256 of each file.
import { createHash } from 'node:crypto'
import { execFileSync } from 'node:child_process'
import { copyFileSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { join, resolve } from 'node:path'

const repo = process.argv[2]
if (!repo) {
  console.error('usage: node scripts/vendor-engravings.mjs <path-to-engravings-film-checkout>')
  process.exit(1)
}
const root = resolve(repo)
const src = join(root, 'out')
const out = resolve('public', 'media', 'engravings-drawn-live')
rmSync(out, { recursive: true, force: true })
mkdirSync(out, { recursive: true })

const files = [
  'engravings-drawn-live-1920x1080.webm',
  'engravings-drawn-live-1920x1080.mp4',
  'engravings-drawn-live-1080x1920.mp4',
  'engravings-drawn-live-1920x1080-poster.webp',
  'engravings-drawn-live.en.vtt',
]
const sums = files.map((f) => {
  copyFileSync(join(src, f), join(out, f))
  return `${createHash('sha256').update(readFileSync(join(out, f))).digest('hex')}  ${f}`
})

const commit = execFileSync('git', ['-C', root, 'log', '-1', '--format=%H', '--', '.']).toString().trim()
writeFileSync(
  join(out, 'VENDORED.txt'),
  `Rendered from engravings-film (source commit ${commit}).\nDo not edit; rerun scripts/vendor-engravings.mjs.\n\n${sums.join('\n')}\n`,
)
console.log(`vendored engravings-film ${commit.slice(0, 7)} into ${out}`)
