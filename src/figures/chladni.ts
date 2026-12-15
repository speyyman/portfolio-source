/**
 * The live figures for "Sound, made visible": a steel plate driven at a
 * frequency, with sand, computed by the chladni library (vendored in
 * src/vendor/chladni from projects/chladni). Drawn into an RGBA buffer, so
 * the same code paints the canvas in the browser and the static posters at
 * build time. Colours are the site's: forest plate, bone sand.
 */
import { encodePNG } from 'plate-engine'
import { Bench } from '../vendor/chladni/index.js'
import type { ChladniShape } from './chladniSpecs'
import { CHLADNI_DEFAULT, CHLADNI_GRAINS, CHLADNI_PX, CHLADNI_SETTLE } from './chladniSpecs'

export { Bench }

const PLATE = [0x1a, 0x22, 0x30]
const SAND = [0xe7, 0xec, 0xf2]

export function makeBench(shape: ChladniShape) {
  const bench = new Bench({ shape: shape === 'disc' ? 'circle' : 'square', size: 96, grains: CHLADNI_GRAINS, seed: 5 })
  bench.setHz(bench.resonances[CHLADNI_DEFAULT[shape]]!.hz)
  return bench
}

/** The plate and its sand as RGBA, transparent outside the plate. */
export function paint(bench: Bench, size = CHLADNI_PX, out = new Uint8ClampedArray(new ArrayBuffer(size * size * 4))): Uint8ClampedArray<ArrayBuffer> {
  out.fill(0)
  const disc = bench.shape === 'circle'
  for (let y = 0; y < size; y++)
    for (let x = 0; x < size; x++) {
      const u = ((x + 0.5) / size) * 2 - 1
      const v = ((y + 0.5) / size) * 2 - 1
      if (disc && u * u + v * v > 1) continue
      const o = (y * size + x) * 4
      out[o] = PLATE[0]!
      out[o + 1] = PLATE[1]!
      out[o + 2] = PLATE[2]!
      out[o + 3] = 255
    }
  const { x: gx, y: gy } = bench.sand
  for (let i = 0; i < gx.length; i++) {
    const px = Math.floor(((gx[i]! + 1) / 2) * size)
    const py = Math.floor(((gy[i]! + 1) / 2) * size)
    if (px < 0 || px >= size || py < 0 || py >= size) continue
    const o = (py * size + px) * 4
    out[o] = SAND[0]!
    out[o + 1] = SAND[1]!
    out[o + 2] = SAND[2]!
    out[o + 3] = 255
  }
  return out
}

/** Build time: each figure's opening state, sand settled, as a PNG (the static frame before JavaScript). */
export async function chladniPosters(): Promise<Record<ChladniShape, Uint8Array>> {
  const out = {} as Record<ChladniShape, Uint8Array>
  for (const shape of ['square', 'disc'] as const) {
    const bench = makeBench(shape)
    bench.step(CHLADNI_SETTLE)
    out[shape] = await encodePNG({ width: CHLADNI_PX, height: CHLADNI_PX, data: paint(bench) })
  }
  return out
}
