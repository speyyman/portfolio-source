import type { APIRoute } from 'astro'
import { getPieces, getWork, pieceBase, pieceHref, workPath } from '../lib/content'
import { site as info } from '../site'

// Static tools vendored under public/lab/ belong in the sitemap too.
const lab = Object.keys(import.meta.glob('/public/lab/*/index.html', { query: '?url' })).map((f) => f.replace('/public', '').replace('index.html', ''))

export const GET: APIRoute = async ({ site }) => {
  const own: string[] = []
  for (const p of await getPieces()) if ((await pieceHref(p)) === pieceBase(p)) own.push(pieceBase(p))
  const paths = ['/', '/about/', '/work/', ...info.sections.map((s) => `/${s.id}/`), ...(await getWork()).map(workPath), ...own, ...lab]
  const urls = paths.map((p) => `  <url><loc>${new URL(p, site).href}</loc></url>`).join('\n')
  return new Response(`<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls}\n</urlset>\n`, {
    headers: { 'Content-Type': 'application/xml' },
  })
}
