import type { APIRoute } from 'astro'
import { chladniPosters } from '../../figures/chladni'
import { posterPNGs } from '../../figures/fourRules'

// Each live figure's opening state, drawn at build time: the static frame shown before JavaScript.
export async function getStaticPaths() {
  const plates = Object.entries(await posterPNGs()).map(([k, png]) => ({ params: { name: `fig-${k}` }, props: { png } }))
  const sand = Object.entries(await chladniPosters()).map(([k, png]) => ({ params: { name: `fig-plate-${k}` }, props: { png } }))
  return [...plates, ...sand]
}

export const GET: APIRoute = ({ props }) => new Response(new Uint8Array(props.png as Uint8Array), { headers: { 'Content-Type': 'image/png' } })
