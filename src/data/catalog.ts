import { getPieces, getWork, pieceHref, workPath } from '../lib/content'
import { groups, site, type Section } from '../site'
import { blurbs } from './blurbs'

export type Item = { key: string; title: string; href: string; kind: string; blurb: string; subject?: string }
export type Shelf = Section & { items: Item[] }

const length = (s: number) => `${Math.floor(s / 60)} min ${Math.round(s % 60)} s`

// The four chapters of the Sudan film add up to 822.5 seconds. It has a soundtrack, the other films are silent.
/** Every category with what is in it: projects, films and essays together. */
export async function getShelves(): Promise<Shelf[]> {
  const work = (await getWork()).map((w) => ({ group: w.data.group, key: w.id, title: w.data.title, href: workPath(w), kind: w.id === 'sudan-film' ? length(823) : w.data.kind, subject: w.data.subject as string | undefined, blurb: w.data.summary }))
  const rank = Object.keys(blurbs)
  const place = (key: string) => (rank.includes(key) ? rank.indexOf(key) : rank.length)
  const pieces = (
    await Promise.all(
      (await getPieces()).map(async (p) => ({
        group: p.data.kind === 'film' ? 'Films' : 'Essays',
        key: `piece:${p.id}`,
        title: p.data.title,
        href: await pieceHref(p),
        kind: p.data.video ? `${length(p.data.video.duration)}, silent` : '',
        subject: undefined,
        blurb: p.data.lede,
      })),
    )
  ).sort((a, b) => place(a.key) - place(b.key))
  const all = [...work, ...pieces].map(({ group, ...i }) => ({ group, item: { ...i, blurb: blurbs[i.key] ?? i.blurb } as Item }))
  // A group that is not one of the categories would vanish from every list, so the build stops.
  const stray = all.find((a) => !groups.includes(a.group))
  if (stray) throw new Error(`${stray.item.key}: group "${stray.group}" is not a category in src/site.ts`)
  return site.sections.map((s) => ({ ...s, items: all.filter((a) => a.group === s.title).map((a) => a.item) }))
}
