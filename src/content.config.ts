import { defineCollection } from 'astro:content'
import { glob } from 'astro/loaders'
import { z } from 'astro/zod'

const link = z.object({ label: z.string(), href: z.string() })
const fact = z.object({ k: z.string(), v: z.string() })
/** The span a page covers or was built over, shown with its own label. */
const period = z.object({ label: z.enum(['Covers', 'Built', 'Team project']), value: z.string(), short: z.string() })

// One file per project: src/content/work/<slug>.md. See README.md.
const work = defineCollection({
  loader: glob({ pattern: '*.{md,mdx}', base: './src/content/work' }),
  schema: z.looseObject({
    title: z.string(),
    navTitle: z.string().optional(),
    summary: z.string(),
    description: z.string().optional(),
    /** The title of its category in src/site.ts. */
    group: z.string(),
    /** Heading it sits under on its category's page. */
    subject: z.string().optional(),
    kind: z.string(),
    /** Only "done" entries are built and listed. */
    status: z.enum(['done', 'wip', 'planned']),
    /** A short public note, such as "Not deployed". */
    state: z.string().optional(),
    /** First publication on any version of this site: an ISO date where it is known. */
    date: z.coerce.string(),
    /** What the page covers or when it was built, for example { label: 'Covers', value: '1989 to 2025', short: '1989–2025' }. */
    period: period.optional(),
    /** The month of the last substantive change, such as "December 2026". */
    /** When the data was downloaded (ISO date, US Central time). Data pages only. */
    downloaded: z.coerce.string().optional(),
    /** Names of the analysis folders behind the page, linked from the Code row once the repository is public. */
    code: z.array(z.string()).optional(),
    /** Slugs of entries to cross-reference. */
    see: z.array(z.string()).default([]),
    plates: z.number().optional(),
    video: z.boolean().optional(),
    order: z.number().default(100),
    /** The address, when it is not /work/<slug>/ (used for /research/<slug>/). */
    path: z.string().optional(),
    sources: z.array(z.string()).default([]),
    licence: z.string().optional(),
    links: z.array(link).default([]),
    facts: z.array(fact).default([]),
    /** Headline figures shown under the title, each taken from the text of the page. */
    stats: z.array(fact).optional(),
    tool: link.optional(),
    image: z.string().optional(),
    imageAlt: z.string().default(''),
    tags: z.array(z.string()).default([]),
    citation: z.object({ title: z.string(), version: z.string(), doi: z.string(), pdf: z.string() }).optional(),
  }),
})

// Essays and films: src/content/pieces/<slug>.md(x).
const pieces = defineCollection({
  loader: glob({ pattern: '*.{md,mdx}', base: './src/content/pieces' }),
  schema: z.looseObject({
    title: z.string(),
    lede: z.string(),
    description: z.string(),
    kind: z.enum(['essay', 'film']),
    /** Slug of the work entry this is read on. Without it the piece has its own page. */
    project: z.string().optional(),
    /** Read on its own page, even though it belongs to a project. */
    ownPage: z.boolean().optional(),
    see: z.array(z.string()).default([]),
    date: z.coerce.string(),
    meta: z.array(fact).default([]),
    video: z
      .object({
        webm: z.string(),
        mp4: z.string(),
        vertical: z.string().optional(),
        poster: z.string(),
        captions: z.string(),
        width: z.number(),
        height: z.number(),
        duration: z.number(),
      })
      .optional(),
  }),
})

export const collections = { work, pieces }
