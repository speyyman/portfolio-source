export type Section = { id: string; title: string; /** One line under the title of its page. */ line: string }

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
    { label: 'Work', href: '/work/' },
    { label: 'Films', href: '/films/' },
    { label: 'Essays', href: '/essays/' },
    { label: 'About', href: '/about/' },
  ],
  ogImage: '/og.png',
  themeColors: { dark: '#0d0e0f', light: '#f5f6f6' },
  /** The categories, in the home page's order. Each has a page at /<id>/. A work entry's `group` is its category's title; films and essays join theirs by kind. */
  sections: [
    { id: 'software', title: 'Software', line: 'Things I designed and built, from a music backend to a simulated steel plate.' },
    { id: 'research', title: 'Research', line: 'Studies of solar forecasts, sanctions lists, conflict and rights.' },
    { id: 'desk-reviews', title: 'Desk reviews', line: 'What public filings and published lists show about companies.' },
    { id: 'films', title: 'Films', line: 'Short films with captions and no narration.' },
    { id: 'essays', title: 'Essays', line: 'Longer pieces on forecasts, plants and notes.' },
  ] satisfies Section[] as Section[],
}

/** Order of the categories in lists. */
export const groups = site.sections.map((s) => s.title)

/** A link into the code repository, or nothing while it is private. */
export const codeUrl = (path = '') => (site.code ? `${site.code.replace(/\/$/, '')}${path}` : undefined)
/** The address of an analysis folder in the repository, if the repository is public. */
export const analysisUrl = (name: string) => codeUrl(`/tree/main/analysis/${name}`)
