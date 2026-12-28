/** The pitches of the plate that make a clear pattern, in Hz. Each has its files in public/art (made by sand-patterns). */
export const PITCHES = [5082, 1973, 3009, 4474, 2174, 5115, 3956, 1455]

export const label = (hz: number) => `${hz.toLocaleString('en-US')} Hz`
