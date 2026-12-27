/**
 * The figure for each project, film and essay: public/art/<art>-light.webp and -dark.webp, square.
 * Keys are work slugs, and `piece:<slug>` for essays and films. Lists follow the order in src/content
 * for projects and the order here for essays and films. Something with no entry is listed without a figure.
 */
export type Art = {
  art: string
  alt: string
  /** A short name for the home page, where a title has one line. */
  label?: string
  /** What the figure shows, in a few words. */
  cap: string
  /** The same in full, for its own page. */
  caption: string
  /** One line about the work itself. */
  blurb: string
}

export const art: Record<string, Art> = {
  'sound-made-visible': { art: 'chladni-1973', alt: 'Sand along curved lines on a square plate, a flower inside a diamond', cap: 'Sand on a plate, 1,973 Hz', caption: 'Where sand settles on a simulated steel plate at 1,973 Hz.', blurb: 'Sand patterns on a simulated steel plate, with a film and a plate you can drive' },
  'second-brain-os': { art: 'sorting', alt: 'Lines crossing over one another until they run straight', cap: '48 lines being sorted', caption: '48 shuffled lines, sorted by swapping neighbours.', blurb: 'Notes sorted into folders, with my approval' },
  plate: { art: 'sunflower', alt: 'Seeds in a spiral', cap: '619 seeds, 137.5 degrees apart', caption: '619 seeds, each turned 137.5 degrees from the last.', blurb: 'Images drawn from code in your browser' },
  'streaming-platform': { art: 'signatures', alt: 'A grid of black and white squares', cap: 'Four example link signatures', caption: 'Signatures of four example download links. Changing one letter changes about half the squares.', blurb: 'Audio, download links and an artist portal' },
  'solar-two-sites': { art: 'sun-curves', label: 'Solar forecast skill', alt: 'Stacked arches, widest in the middle', cap: "The sun's height, all year", caption: "The sun's height through the day at Arbuckle, California, every two weeks from December to December. Computed from date and latitude.", blurb: 'Day-ahead forecasts tested at two US solar plants' },
  'solar-yield-forecast': { art: 'sun-week', alt: 'A field of dots, large in the middle and small at the edges', cap: "The sun's height, by week", caption: "Each dot is half an hour in one week at Mafraq, Jordan, sized by the sun's height. Computed from date and latitude.", blurb: 'Next-hour and next-day output of a plant in Jordan' },
  'listing-network': { art: 'network', label: 'Sanctions network', alt: 'A branching network of dots and lines', cap: 'Linked organisations, US list', caption: 'The largest linked group on the US list: 1,126 organisations and addresses, drawn with linked ones close together.', blurb: "Whether the US list's own links predicted later UK and EU listings" },
  'sudan-conflict': { art: 'sudan-events', label: 'Sudan: war and aid', alt: 'Outline of Sudan with circles, most in Darfur, Kordofan and around Khartoum', cap: 'Recorded events. Source: UCDP', caption: 'Places with recorded events since April 2023. Circle area is the number of events, not deaths. Some positions are approximate. Source: UCDP GED 26.1. Boundaries: Natural Earth.', blurb: 'Recorded deaths since 1989, and in the war since 2023' },
  'asylum-decisions': { art: 'protection', label: 'Asylum decisions', alt: 'Horizontal bars in two groups, each from longest to shortest', cap: 'Protection rates. Source: UNHCR', caption: 'Each line is one country in one year. The thick part is the share of first decisions that gave protection. Afghans above, Sudanese below. Countries with at least 1,000 decisions. Source: UNHCR.', blurb: 'Protection rates for two nationalities, by country' },
  'civil-liberties': { art: 'liberties', label: 'Civil liberties', alt: 'Stacked curves whose peak moves from left to right over time', cap: 'V-Dem index, 1905 to 2025', caption: 'How countries spread from low to high civil liberties, every five years from 1905. 2025 is in red. Source: V-Dem, via Our World in Data.', blurb: 'Which countries clearly rose or fell in ten years' },
  'ericsson-due-diligence': { art: 'net-income', label: 'Ericsson review', alt: 'Eleven bars above and below a line. 2017, 2018 and 2023 are below it', cap: 'Net income. Source: SEC filings', caption: "Ericsson's net income each year, 2015 to 2025. Red is a loss. Source: annual reports filed with the SEC.", blurb: 'Results, bribery cases and open lawsuits, from public filings' },
  'sanctions-lag': { art: 'listing-gaps', label: 'Sanctions timing', alt: 'Half circles that all start at one point, most opening to the right', cap: 'Gaps between listing dates', caption: 'Each arc is one Russian organisation. Its width is the gap between the US listing and the UK (above) or EU (below). To the right, the US was first.', blurb: 'Which of the US, UK and EU listed first, and how names match' },
  'sudan-film': { art: 'khartoum', alt: 'A street plan split by the empty shape of the Nile', cap: '© OpenStreetMap contributors', caption: 'Streets of Khartoum, Omdurman and Bahri where the two Niles meet. © OpenStreetMap contributors.', blurb: 'A captioned film about the war, in four chapters' },
  'piece:sound-made-visible': { art: 'chladni-5082', alt: 'Sand in a star with curved lines around it', cap: 'Sand on a plate, 5,082 Hz', caption: 'Sand on a simulated steel plate at 5,082 Hz.', blurb: 'Sand on a steel plate, one frequency at a time' },
  'piece:engravings-drawn-live': { art: 'moon', alt: 'A half-lit moon made of dots', cap: 'A sphere lit from one side', caption: 'A sphere lit from one side. Each dot is sized by the light that reaches it.', blurb: 'A fern, a sunflower and the moon, drawn from their rules' },
  'piece:where-the-forecast-failed': { art: 'missed-days', alt: 'A grid of dots. The first third are large', cap: '181 of 549 days missed', caption: '549 days at Arbuckle, California. The large dots count the 181 days the forecast missed by more than one rated hour.', blurb: 'The worst days of a solar forecast, one by one' },
  'piece:four-rules-and-a-fern': { art: 'fern', alt: 'A fern made of points', cap: '90,000 points, four rules', caption: '90,000 points from four rules, chosen by dice.', blurb: 'Where the detail in a plant comes from' },
  'piece:an-inbox-that-sorts-itself': { art: 'notes', alt: 'Small cards, scattered at the top and in neat rows at the bottom', cap: 'Notes settling into rows', caption: 'Notes settling into rows. A drawing, without data.', blurb: 'A note system that asks before it files' },
}

/** The figure each category opens with on the home page, where it is not the first in its list. */
export const lead: Record<string, string> = { Research: 'civil-liberties' }
