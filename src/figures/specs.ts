/**
 * The live figures' controls, defaults and readouts. Kept apart from
 * fourRules.ts so the page can show them (and the build can prerender them)
 * without loading plate-engine; the engine is fetched only to draw.
 */

export type FigureKind = 'fern' | 'phyllotaxis' | 'lsystem'

export type FigureState =
  | { kind: 'fern'; weights: number[] }
  | { kind: 'phyllotaxis'; angle: number }
  | { kind: 'lsystem'; n: number; angle: number }

/** Plate sizes in cells; the page draws each cell 2 px square, as the site's plates do. */
export const FIGURE_SIZE: Record<FigureKind, { w: number; h: number }> = {
  fern: { w: 240, h: 300 },
  phyllotaxis: { w: 280, h: 280 },
  lsystem: { w: 280, h: 300 },
}

/** 180 × (3 − √5) degrees, about 137.508. */
export const GOLDEN = 180 * (3 - Math.sqrt(5))

export const FERN_NAMES = ['Stem', 'Frond', 'Left leaflet', 'Right leaflet'] as const
/** Barnsley's weights, in percent. */
export const FERN_BARNSLEY = [1, 85, 7, 7]

/**
 * The bracketed L-system of figure 1.24(d) in Prusinkiewicz and Lindenmayer,
 * The Algorithmic Beauty of Plants: axiom X, X → F[+X]F[−X]+X, F → FF,
 * drawn there with n = 7 and δ = 20°.
 */
export const LSYSTEM = { axiom: 'X', rules: { X: 'F[+X]F[-X]+X', F: 'FF' } as Record<string, string>, n: 7, angle: 20 }

export function expand(n: number): string {
  let s = LSYSTEM.axiom
  for (let i = 0; i < n; i++) s = s.replace(/[XF]/g, (c) => LSYSTEM.rules[c] ?? c)
  return s
}

export const DEFAULTS: { [K in FigureKind]: Extract<FigureState, { kind: K }> } = {
  fern: { kind: 'fern', weights: [...FERN_BARNSLEY] },
  phyllotaxis: { kind: 'phyllotaxis', angle: GOLDEN },
  lsystem: { kind: 'lsystem', n: LSYSTEM.n, angle: LSYSTEM.angle },
}

/** Weights normalised to probabilities. */
export const probabilities = (weights: readonly number[]) => {
  const total = weights.reduce((a, b) => a + Math.max(0, b), 0)
  return weights.map((x) => (total > 0 ? Math.max(0, x) / total : 0))
}

const pct = (p: number) => `${(p * 100).toFixed(1)}%`

/** The numbers shown under a figure, for any state. */
export function readoutFor(state: FigureState): { k: string; v: string }[] {
  if (state.kind === 'fern') return probabilities(state.weights).map((p, i) => ({ k: FERN_NAMES[i]!, v: pct(p) }))
  if (state.kind === 'phyllotaxis')
    return [
      { k: 'Turn per seed', v: `${state.angle.toFixed(3)}°` },
      { k: 'Share of a full turn', v: (state.angle / 360).toFixed(5) },
    ]
  const s = expand(state.n)
  let segments = 0
  for (const c of s) if (c === 'F') segments++
  return [
    { k: 'Rewrites', v: String(state.n) },
    { k: 'Branch angle', v: `${state.angle}°` },
    { k: 'Symbols', v: s.length.toLocaleString('en-US') },
    { k: 'Line segments', v: segments.toLocaleString('en-US') },
  ]
}

export const posterPath = (kind: FigureKind) => `/figures/fig-${kind}.png`
