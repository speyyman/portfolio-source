# speyyman.github.io

Personal site: work samples in data, software, films and essays. Astro, with React islands for the interactive figures.

## Commands

```bash
npm install
npm run dev        # http://localhost:4321
npm run build      # static site in dist/
npm run preview    # serve dist/
npm run typecheck
```

## Add a project

Drop one file in `src/content/work/`, named for its address: `my-project.md` is served at `/work/my-project/`.

```md
---
title: "My project"
summary: "One or two sentences."
group: "Research"            # the title of a category in src/site.ts
subject: "Conflict and rights"   # optional: heading on the category's page
order: 1                     # position within the category
kind: "Data analysis"        # shown above the title
status: "done"               # only "done" is built and listed; also "wip", "planned"
date: "2026-12-14"           # first published on this site (an ISO date)
period: {"label":"Covers","value":"1989 to 2025","short":"1989–2025"}   # label is Covers, Built or Team project
downloaded: "2026-12-14"     # optional: when the data was downloaded (US Central time), data pages only
code: ["sudan-conflict"]     # optional: analysis folders behind the page, linked in the Code row
sources: ["UCDP GED 25.1"]   # optional
licence: "CC BY 4.0"         # optional
links: [{"label":"Code","href":"https://github.com/..."}]
facts: [{"k":"Role","v":"Design and build"}]
---

The text, in Markdown (or `.mdx` to use components).
```

Other optional fields are listed in `src/content.config.ts`. The home page, the sitemap and the
previous/next links follow from the file.

- **Dates.** Each page shows `period` (with its own label), "First published" from `date`, then
  `downloaded` where set. Only `date` is a publication date.
- **Categories.** Defined in `src/site.ts` (`site.sections`), each with a page at `/<id>/`. A page's `group` is its
  category's title and `order` its place there. Films and essays from `src/content/pieces/` join theirs by `kind`.
  A `group` that is not a category stops the build. Previous and next links stay inside the category.
- **One line in a list.** Add the slug to `src/data/blurbs.ts`. Without it the page's own summary is shown.
- **Home page.** One screen: the name, a short introduction, the menu and sand on a simulated steel plate. Each opening
  shows one of eight pitches (`src/scripts/pitches.ts`), and the pitch in the caption is a button for the next one. Each
  pitch has `<hz>-light.webp`, `<hz>-dark.webp` and `<hz>.bin` (the grains at rest) in `public/art/`. The motion comes from
  the chladni library in `src/scripts/sand.ts`. The other pages have no decorative pictures.
- **Plates** (figures) are numbered in page order. In `.mdx` use `components/Plate.astro`; in `.md` write
  `<figure class="plate"><p class="plate-label"><span>Title</span></p><div class="plate-area">...</div><figcaption>...</figcaption></figure>`.

## Add an essay or film

A file in `src/content/pieces/` with `kind: "essay"` or `"film"`. With `project: "<slug>"` it is read on that
entry's page, and `/writing/<name>/` or `/media/<name>/` redirects there. Without it, that address is its page. With `ownPage: true` it keeps that address and the project page
links to it.

## Pages that moved

A page merged into another is listed in `src/data/moved.ts`: its address, the page it went to, and a map from
its old `#ids` to new addresses. Delete the page's file and its address becomes a stub that forwards the
reader (the map is also in a `moved-anchors` meta tag). The old
`/media/` index redirects to `/films/` and `/writing/` to `/essays/`.

## Links to code

`site.code` in `src/site.ts` is the public repository's address. The Code row of the info box, the
"Code: analysis/<name>/" lines under figures, the footer and the About page link to it, or to
`<repo>/tree/main/analysis/<name>` (`src/lib/code-links.mjs`, run at the end of a build, does the lines under figures).

Code in pages is highlighted with Shiki in a light and a dark theme (`astro.config.mjs`), chosen by the
reader's colour scheme.

Pages with at least five headings and more than 900 words get a contents list on their own.

## Where things are

- Data work: `analysis/<name>/` holds `fetch.py`, `build.py` and `check.py`. Downloads go to `raw/`, which is
  not committed, and `out/provenance.json` records each one. Some folders read another folder's downloads;
  the script says which.
- Share images: `OG=1 npm run build` adds the cards as pages under `/og-card/`, which are saved as pictures in `public/og/`.
- Look: `src/styles/theme.css` and `src/layouts/Layout.astro`.
- Name, one line, links: `src/site.ts`.
- The video files of the films are left out of this public copy. They play at
  <https://speyyman.github.io/work/sudan-film/>.
- Vendored files (charts, films, Plate Studio, the chladni library): the `scripts/vendor-*.mjs` scripts.
- `scripts/four-rules-numbers.ts` and `sound-numbers.ts` compute every number the two essays quote.

## Deploying

A push to `main` in the private working copy builds the site and publishes the result to `speyyman/speyyman.github.io`,
which GitHub Pages serves. The public copy of the source is updated by hand after larger changes.

## Code and data

The code is MIT licensed (see `LICENSE`). It covers the site and every script in `analysis/`. The data files in
`analysis/*/out/` are derived from public sources, and each keeps its source's licence, which the page that uses
it states. Raw downloads are not committed: run a folder's `fetch.py` to get them again.
