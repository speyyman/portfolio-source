import type { APIRoute } from 'astro'
import { getPieces, getWork, pieceHref, workPath } from '../lib/content'
import { site as info } from '../site'

const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')

// Projects, essays and films by first publication, newest first.
export const GET: APIRoute = async ({ site }) => {
  const work = (await getWork()).map((w) => ({ href: workPath(w), title: w.data.title, summary: w.data.summary, date: w.data.date }))
  const pieces = await Promise.all((await getPieces()).map(async (p) => ({ href: await pieceHref(p), title: p.data.title, summary: p.data.lede, date: p.data.date })))
  const items = [...work, ...pieces].sort((a, b) => b.date.localeCompare(a.date))
  const entries = items.map((i) => {
    const url = new URL(i.href, site).href
    return `  <item><title>${esc(i.title)}</title><link>${url}</link><guid>${url}</guid><pubDate>${new Date(`${i.date}T12:00:00Z`).toUTCString()}</pubDate><description>${esc(i.summary)}</description></item>`
  })
  return new Response(
    `<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>\n  <title>${esc(info.name)}</title><link>${new URL('/', site).href}</link><description>${esc(info.line)}</description><language>en</language>\n  <atom:link href="${new URL('/rss.xml', site).href}" rel="self" type="application/rss+xml"/>\n${entries.join('\n')}\n</channel></rss>\n`,
    { headers: { 'Content-Type': 'application/rss+xml; charset=utf-8' } },
  )
}
