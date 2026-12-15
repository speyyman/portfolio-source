/**
 * The home page covers: colour, art and blurb by project. The order comes from each entry's `group` and
 * `order`, not from here. A project that is not listed here still appears, with a plain cover. Art is white on transparent in public/covers/
 * (made by scripts/covers.py); `ink: 'dark'` draws it and the lettering in near-black.
 */
export type Face = 'condensed' | 'wide' | 'bold' | 'light' | 'serif' | 'italic'
export type CoverSpec = { bg: string; ink: 'light' | 'dark'; face: Face; art?: string; wide?: boolean; caption?: string; blurb?: string }

export const covers: Record<string, CoverSpec> = {
  'sudan-conflict': { bg: '#2e6670', ink: 'light', face: 'condensed', art: 'sudan', wide: true, caption: 'Deaths per year in Sudan, best estimate, 1989 to 2025', blurb: 'Recorded deaths since 1989, and in the war since 2023' },
  displacement: { bg: '#e4dfd3', ink: 'dark', face: 'condensed', art: 'displacement', blurb: 'People from Sudan displaced at home and abroad' },
  'sudan-funding': { bg: '#c07d5e', ink: 'dark', face: 'condensed', art: 'funding', blurb: 'What the aid plans asked for and what was reported' },
  'conflict-revisions': { bg: '#73505f', ink: 'light', face: 'condensed', art: 'revisions', blurb: 'What preliminary death counts became a year on' },
  'asylum-decisions': { bg: '#6a7f8c', ink: 'light', face: 'condensed', art: 'asylum', blurb: 'Protection rates for two nationalities, by country' },
  'civil-liberties': { bg: '#1d1d1d', ink: 'light', face: 'condensed', art: 'liberties', blurb: 'Which countries clearly rose or fell in ten years' },
  'solar-two-sites': { bg: '#c9a362', ink: 'dark', face: 'condensed', art: 'sun', wide: true, blurb: 'Day-ahead forecasts tested at two US solar plants' },
  'solar-yield-forecast': { bg: '#446555', ink: 'light', face: 'condensed', art: 'stripes', blurb: 'Next-hour and next-day output of a plant in Jordan' },
  'ericsson-due-diligence': { bg: '#cbc4b4', ink: 'dark', face: 'condensed', art: 'ericsson', wide: true, blurb: 'Results, bribery cases and open lawsuits, from public filings' },
  'sanctions-lag': { bg: '#3f5a6b', ink: 'light', face: 'condensed', art: 'lag', wide: true, blurb: 'Which of the US, UK and EU listed first, and how names match' },
  'listing-network': { bg: '#7a3f3b', ink: 'light', face: 'condensed', art: 'lag', wide: true, blurb: 'Whether the US list\'s own links predicted later UK and EU listings' },
  'second-brain-os': { bg: '#a9b487', ink: 'dark', face: 'condensed', art: 'inbox', blurb: 'Notes sorted into folders, with my approval' },
  plate: { bg: '#44597c', ink: 'light', face: 'condensed', art: 'fern', blurb: 'Images drawn from code in your browser' },
  'sound-made-visible': { bg: '#212d2a', ink: 'light', face: 'condensed', art: 'sand', blurb: 'Sand patterns on a simulated steel plate' },
  'streaming-platform': { bg: '#bd8d91', ink: 'dark', face: 'condensed', art: 'wave', blurb: 'Audio, download links and an artist portal' },
  // Pages that are being merged into others. They keep a cover until their file is deleted.
  'conflict-dataset-essay': { bg: '#e4dfd3', ink: 'dark', face: 'condensed', art: 'missing' },
  'appeals-per-person': { bg: '#8a7a4f', ink: 'light', face: 'condensed', art: 'perhead' },
  'ownership-screen': { bg: '#5b5f6e', ink: 'light', face: 'condensed', art: 'tree' },
  'name-matching': { bg: '#7d5a50', ink: 'light', face: 'condensed', art: 'matching' },
  'sanctions-list': { bg: '#665b80', ink: 'light', face: 'condensed', art: 'sanctions' },
}

const plain: CoverSpec = { bg: '#1d1d1d', ink: 'light', face: 'condensed' }
export const coverOf = (slug: string): CoverSpec => covers[slug] ?? plain
export const coverStyle = (c: CoverSpec) => `--bg-cover:${c.bg};--ink-cover:${c.ink === 'light' ? '#ece7dc' : '#161616'}`
