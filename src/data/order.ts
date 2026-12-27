import { bandOf, getWork, workPath, type Work } from '../lib/content'

export type Entry = { entry: Work; slug: string; href: string; name: string }

/** Every finished project, in the home page's order: by band, then by position in the band. */
export async function getEntries(): Promise<Entry[]> {
  return (await getWork()).map((entry) => ({ entry, slug: entry.id, href: workPath(entry), name: entry.data.navTitle ?? entry.data.title }))
}

/** The previous and next entry within the same band. The ends do not wrap round. */
export function neighbours(all: Entry[], slug: string) {
  const here = all.find((p) => p.slug === slug)
  if (!here) return {}
  const group = here.entry.data.group
  const band = all.filter((p) => p.entry.data.group === group)
  const i = band.indexOf(here)
  const b = bandOf(group)
  return { prev: band[i - 1], next: band[i + 1], band: { title: group, href: `${b?.writing ? '/writing/' : '/'}#${b?.id ?? 'index'}` } }
}

export const yearOf = (date: string) => /\b(19|20)\d{2}\b/.exec(date)?.[0] ?? ''
