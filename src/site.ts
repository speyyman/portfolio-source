export type Band = { id: string; title: string; line: string; /** Listed on the Research page. */ research: boolean; /** Listed under Writing, on the home page and the Writing page, instead of as cards. */ writing?: boolean }

export const site = {
  name: 'Saeed Peyman',
  line: "I'm a data scientist and developer. I like taking a question from raw data to something useful.",
  links: [
    { label: 'GitHub', href: 'https://github.com/speyyman' },
    { label: 'Email', href: 'mailto:saeeeed@duck.com' },
  ],
  /**
   * The repository that holds this site and its analysis folders, such as
   * 'https://github.com/speyyman/speyyman.github.io'. Empty while the repository is private:
   * everything that links to code then shows plain text, and links itself once this is set.
   */
  code: 'https://github.com/speyyman/portfolio-source',
  /** GoatCounter site code, the part before .goatcounter.com. Empty turns visit counting off. */
  analytics: 'speyyman',
  /** The header, after the brand. Email is added after these. */
  nav: [
    { label: 'Work', href: '/#index' },
    { label: 'Research', href: '/research/' },
    { label: 'Writing', href: '/writing/' },
    { label: 'About', href: '/about/' },
  ],
  /** The second list in the footer. */
  footerNav: [
    { label: 'Writing', href: '/writing/' },
    { label: 'Research', href: '/research/' },
    { label: 'About', href: '/about/' },
  ],
  ogImage: '/og.png',
  themeColors: { dark: '#0c0c0c', light: '#f4f1ea' },
  /** The bands, in order: cards on the home page, or a list under Writing. A work entry's `group` is its band's title. */
  bands: [
    { id: 'conflict', title: 'Conflict, displacement and aid', line: 'Violence, displacement, asylum, aid and rights, from public records.', research: true },
    { id: 'forecasting', title: 'Forecasting research', line: 'Solar power forecasts, scored against simple baselines.', research: true },
    { id: 'sanctions', title: 'Sanctions and due diligence', line: 'What public filings and sanctions lists show about companies.', research: false, writing: true },
    { id: 'builds', title: 'Things I built', line: 'Tools, simulations and a streaming backend.', research: false },
  ] satisfies Band[] as Band[],
  /** Groups from before the bands, still shown on the Research page until the content is moved. */
  legacyResearchGroups: ['Data & research'],
}

/** Order of the groups on the home page and in lists. */
export const groups = site.bands.map((b) => b.title)

/** A link into the code repository, or nothing while it is private. */
export const codeUrl = (path = '') => (site.code ? `${site.code.replace(/\/$/, '')}${path}` : undefined)
/** The address of an analysis folder in the repository, if the repository is public. */
export const analysisUrl = (name: string) => codeUrl(`/tree/main/analysis/${name}`)
