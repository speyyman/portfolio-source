import { sectionOf, getWork, workPath, type Work } from '../lib/content'

export type Entry = { entry: Work; slug: string; href: string; name: string }

/** Every finished project, in order: by category, then by position in it. */
export async function getEntries(): Promise<Entry[]> {
  return (await getWork()).map((entry) => ({ entry, slug: entry.id, href: workPath(entry), name: entry.data.navTitle ?? entry.data.title }))
}

/** The previous and next entry within the same category. The ends do not wrap round. */
export function neighbours(all: Entry[], slug: string) {
  const here = all.find((p) => p.slug === slug)
  if (!here) return {}
  const group = here.entry.data.group
  const list = all.filter((p) => p.entry.data.group === group)
  const i = list.indexOf(here)
  const s = sectionOf(group)
  return { prev: list[i - 1], next: list[i + 1], section: { title: group, href: s ? `/${s.id}/` : '/work/' } }
}

export const yearOf = (date: string) => /\b(19|20)\d{2}\b/.exec(date)?.[0] ?? ''
