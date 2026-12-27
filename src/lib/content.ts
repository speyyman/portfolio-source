import { getCollection, type CollectionEntry } from 'astro:content'
import { groups, site } from '../site'

export type Work = CollectionEntry<'work'>
export type Piece = CollectionEntry<'pieces'>

export const workPath = (w: Work) => w.data.path ?? `/work/${w.id}/`

/** An essay or film is read on its project's page, unless it has no project or asks for its own page. */
export const pieceBase = (p: Piece) => `/${p.data.kind === 'film' ? 'media' : 'writing'}/${p.id}/`

const rank = (group: string) => {
  const i = groups.indexOf(group)
  return i < 0 ? groups.length : i
}

/** The band a group belongs to, if it is one of the four. */
export const bandOf = (group: string) => site.bands.find((b) => b.title === group)

const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
/** "2026-12-14" becomes "14 December 2026". Anything else is returned as it is. */
export const longDate = (iso: string) => {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso)
  return m ? `${Number(m[3])} ${MONTHS[Number(m[2]) - 1]} ${m[1]}` : iso
}

/** Finished projects only, in the order they are listed. */
export async function getWork(): Promise<Work[]> {
  const all = await getCollection('work', (w) => w.data.status === 'done')
  return all.sort((a, b) => rank(a.data.group) - rank(b.data.group) || a.data.group.localeCompare(b.data.group) || a.data.order - b.data.order)
}

/** Pieces that can be shown: standalone, or belonging to a finished project. Newest first. */
export async function getPieces(): Promise<Piece[]> {
  const done = new Set((await getWork()).map((w) => w.id))
  const all = await getCollection('pieces', (p) => !p.data.project || done.has(p.data.project))
  return all.sort((a, b) => b.data.date.localeCompare(a.data.date) || a.id.localeCompare(b.id))
}

/** The finished project a piece is read on, if it has one. */
export async function hostOf(p: Piece) {
  return (await getWork()).find((w) => w.id === p.data.project)
}

/** Where a piece is read. */
export async function pieceHref(p: Piece): Promise<string> {
  const host = (await getWork()).find((w) => w.id === p.data.project)
  if (!host || p.data.ownPage) return pieceBase(p)
  return `${workPath(host)}#${p.data.kind === 'film' ? 'film' : 'essay'}`
}

/** The "Writing and films" list: every piece, the films that are projects of their own, and the bands kept under Writing. Newest first. */
export async function getWriting() {
  const pieces = await Promise.all(
    (await getPieces()).map(async (p) => {
      const href = await pieceHref(p)
      const host = await hostOf(p)
      const where = host && href !== pieceBase(p) ? ` · on the ${host.data.navTitle ?? host.data.title} page` : ''
      return { band: '', href, title: p.data.title, summary: p.data.lede, date: p.data.date, note: `${p.data.kind === 'film' ? 'Film' : 'Essay'} · ${longDate(p.data.date)}${where}` }
    }),
  )
  const work = (await getWork())
    .map((w) => ({ w, band: bandOf(w.data.group)?.writing ? w.data.group : '' }))
    .filter(({ w, band }) => band || w.data.kind === 'Film')
    .map(({ w, band }) => ({ band, href: workPath(w), title: w.data.title, summary: w.data.summary, date: w.data.date, note: `${w.data.kind} · ${longDate(w.data.date)}` }))
  return [...work, ...pieces].sort((a, b) => b.date.localeCompare(a.date))
}
