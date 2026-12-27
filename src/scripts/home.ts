// The home page: the sand of the opening picture runs into the first figure as the page scrolls.
// Without script, on a narrow window or with reduced motion, both pictures simply stay in place.
const find = <T extends HTMLElement>(s: string) => document.querySelector<T>(s)!
const all = <T extends HTMLElement>(s: string, from: ParentNode = document) => [...from.querySelectorAll<T>(s)]

const wide = matchMedia('(min-width: 760px)')
const calm = matchMedia('(prefers-reduced-motion: reduce)')
const dark = matchMedia('(prefers-color-scheme: dark)')
const header = find('.site-header')
const picture = find('.landing-art')
const text = find('.landing-text')
const place = find('#landing-place')
const index = find('#index')
const others = all('.shelf > *').filter((e) => e !== place)

const canvas = document.createElement('canvas')
canvas.className = 'sand'
canvas.setAttribute('aria-hidden', 'true')
document.body.append(canvas)
const g = canvas.getContext('2d')!

// Four numbers per grain, 0 to 65535: x and y in the opening picture, then x and y in the first figure.
let grains = new Uint16Array(0)
let count = 0
let jitter = new Float32Array(0)
let running = false
let last = ''
let loading = false

async function load() {
  loading = true
  const res = await fetch('/art/sand.bin').catch(() => undefined)
  if (!res?.ok) return
  grains = new Uint16Array(await res.arrayBuffer())
  count = grains.length / 4
  jitter = new Float32Array(count * 3)
  let s = 7
  for (let i = 0; i < jitter.length; i++) {
    s = (s * 16807) % 2147483647
    jitter[i] = (s / 2147483647) * 2 - 1
  }
  setup()
}

const ease = (t: number) => (t < 0 ? 0 : t > 1 ? 1 : t * t * (3 - 2 * t))

function setup() {
  const wanted = wide.matches && !calm.matches
  if (wanted && !loading) load()
  running = wanted && count > 0
  canvas.style.display = running ? 'block' : 'none'
  const d = Math.min(devicePixelRatio || 1, 2)
  canvas.width = innerWidth * d
  canvas.height = innerHeight * d
  last = ''
  update()
}

function draw() {
  const d = canvas.width / innerWidth
  const from = picture.getBoundingClientRect()
  const to = place.getBoundingClientRect()
  const y = scrollY
  const end = Math.max(1, Math.min(y + to.top - 120, document.documentElement.scrollHeight - innerHeight))
  const p = Math.min(1, y / end)
  const key = `${y}|${dark.matches}|${canvas.width}`
  if (key === last) return
  last = key
  g.clearRect(0, 0, canvas.width, canvas.height)
  const landed = p >= 0.995
  place.style.visibility = landed ? '' : 'hidden'
  text.style.opacity = String(1 - ease(p / 0.26))
  text.style.visibility = p > 0.26 ? 'hidden' : ''
  for (const o of others) o.style.opacity = String(ease((p - 0.62) / 0.3))
  if (landed) return
  const e = ease((p - 0.2) / 0.72)
  const spread = Math.sin(Math.PI * Math.min(1, p / 0.96)) ** 1.4 * 0.05
  const size = from.width + (to.width - from.width) * e
  const X = from.left + (to.left - from.left) * e
  const Y = from.top + (to.top + y - end - from.top) * e
  const dot = (1.55 + (Math.max(0.5, (0.72 * to.width) / 240) - 1.55) * e) * d
  const keep = 1 - 0.45 * e
  g.fillStyle = dark.matches ? '#eceeec' : '#0f1112'
  for (let i = 0; i < count; i++) {
    if (((i * 7919) % 1000) / 1000 > keep) continue
    const j = i * 4
    const k = i * 3
    const r = jitter[k + 2]!
    const t = ease((p - 0.18 - (r + 1) * 0.13) / 0.54)
    const x = (grains[j]! + (grains[j + 2]! - grains[j]!) * t) / 65535 + jitter[k]! * spread
    const v = (grains[j + 1]! + (grains[j + 3]! - grains[j + 1]!) * t) / 65535 + jitter[k + 1]! * spread
    const w = dot * (0.72 + (r + 1) * 0.3)
    g.fillRect((X + x * size) * d - w / 2, (Y + v * size) * d - w / 2, w, w)
  }
}

function update() {
  header.classList.toggle('on', index.getBoundingClientRect().top < innerHeight * 0.12)
  picture.style.visibility = running ? 'hidden' : ''
  if (running) return draw()
  place.style.visibility = text.style.opacity = text.style.visibility = ''
  for (const o of others) o.style.opacity = ''
}

// Pointing at a title shows its figure.
if (matchMedia('(hover: hover)').matches)
  for (const shelf of all('.shelf')) {
    const source = shelf.querySelector('source')
    const img = shelf.querySelector('img')
    const cap = shelf.querySelector('.cap')
    if (!source || !img || !cap) continue
    const show = (art: string, caption: string, alt: string) => {
      source.srcset = `/art/${art}-dark.webp`
      img.src = `/art/${art}-light.webp`
      img.alt = alt
      cap.textContent = caption
    }
    const start = [/art\/(.+)-light/.exec(img.src)![1]!, cap.textContent ?? '', img.alt] as const
    const links = all<HTMLAnchorElement>('a[data-art]', shelf)
    for (const a of links) for (const on of ['mouseenter', 'focus']) a.addEventListener(on, () => show(a.dataset.art!, a.dataset.cap!, a.dataset.alt!))
    for (const off of ['mouseleave', 'focusout']) shelf.addEventListener(off, () => show(...start))
    // Fetch the other figures once the pointer reaches the column, so they change at once.
    shelf.addEventListener('mouseenter', () => links.forEach((a) => (new Image().src = `/art/${a.dataset.art}-${dark.matches ? 'dark' : 'light'}.webp`)), { once: true })
  }

let frame = 0
addEventListener('scroll', () => (frame ||= requestAnimationFrame(() => ((frame = 0), update()))), { passive: true })
addEventListener('resize', setup)
for (const m of [wide, calm, dark]) m.addEventListener('change', setup)
setup()
