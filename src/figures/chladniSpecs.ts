/**
 * Settings for the Chladni figures that the page needs without loading the
 * simulation: sizes, the opening resonance, the slider's range.
 */
export type ChladniShape = 'square' | 'disc'

/** Canvas size in pixels; grains are one pixel each. */
export const CHLADNI_PX = 480
export const CHLADNI_GRAINS = 14000
/** Sand steps run at once when motion is reduced, and for the posters. */
export const CHLADNI_SETTLE = 600
/** Opening resonance, by index into each plate's sorted list. */
export const CHLADNI_DEFAULT: Record<ChladniShape, number> = { square: 1, disc: 3 }

/**
 * What the readout shows when the plate opens, so the page says something before (or without) the
 * simulation. These are the opening resonances above, as the bench reports them (82.706 Hz, Ritz
 * mode with omega 19.60 and drive strength 0.92 for the square; 345.65 Hz, one diameter and one
 * circle, strength 1.61 for the disc). Recompute them if CHLADNI_DEFAULT changes.
 */
export const CHLADNI_OPENING: Record<ChladniShape, { hz: string; nearest: string; mode: string; motion: string }> = {
  square: { hz: '82.7 Hz', nearest: '82.7 Hz', mode: '\u03a9 19.60', motion: '0.92' },
  disc: { hz: '346 Hz', nearest: '346 Hz', mode: '1 diameter, 1 circle', motion: '1.61' },
}

export const MIN_HZ = 40
export const MAX_HZ = 1600
export const toHz = (v: number) => MIN_HZ * (MAX_HZ / MIN_HZ) ** (v / 1000)
export const toPos = (hz: number) => (1000 * Math.log(hz / MIN_HZ)) / Math.log(MAX_HZ / MIN_HZ)

export const chladniPosterPath = (shape: ChladniShape) => `/figures/fig-plate-${shape}.png`

export type ChladniSpec = { shape: ChladniShape; alt: string; caption: string }
