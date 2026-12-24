# speyyman.github.io

Personal site: work samples, one cover each. Astro, with React islands for the interactive figures.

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
group: "Conflict, displacement and aid"   # the title of one of the four bands in src/site.ts
order: 1                     # position within the band
kind: "Data analysis"        # shown on the cover and above the title
status: "done"               # only "done" is built and listed; also "wip", "planned"
date: "2026-12-14"           # first published on this site (an ISO date)
period: {"label":"Covers","value":"1989 to 2025","short":"1989–2025"}   # label is Covers, Built or Team project
updated: "December 2026"     # optional: month of the last substantive change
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

- **Dates.** Each page shows `period` (with its own label), "First published" from `date`, then `updated` and
  `downloaded` where set. Only `date` is a publication date.
- **Bands.** The home page has four bands, defined in `src/site.ts` (`site.bands`). A page's `group` is its
  band's title and `order` its place in the band. Previous and next links stay inside the band and do not wrap.
  The Research page lists the bands marked `research`. The Writing band lists the essays and films by date.
- **Cover.** Add the slug to `src/data/covers.ts` to choose its color, lettering, art and wide tile (one
  typeface, `condensed`, on every cover); without an entry it gets a plain cover. Art is white on transparent in
  `public/covers/`, made by `scripts/covers.py`.
- **Plates** (figures) are numbered in page order. In `.mdx` use `components/Plate.astro`; in `.md` write
  `<figure class="plate"><p class="plate-label"><span>Title</span></p><div class="plate-area">...</div><figcaption>...</figcaption></figure>`.

## Add an essay or film

A file in `src/content/pieces/` with `kind: "essay"` or `"film"`. With `project: "<slug>"` it is read on that
entry's page, and `/writing/<name>/` or `/media/<name>/` redirects there. Without it, that address is its page. With `ownPage: true` it keeps that address and the project page
links to it.

## Pages that moved

A page merged into another is listed in `src/data/moved.ts`: its address, the page it went to, and a map from
its old `#ids` to new addresses. Delete the page's file and its address becomes a stub that forwards the
reader (the map is also in a `moved-anchors` meta tag, which `tools/check-urls.mjs` follows). The old
`/media/` index redirects to `/writing/`.

## Links to code

`site.code` in `src/site.ts` is the public repository's address, empty while it is private. While it is empty,
the Code row of the info box, the "Code: analysis/<name>/" lines under plates, the footer and the About page
show plain text or nothing. Set it and they link to `<repo>/tree/main/analysis/<name>` on the next build
(`src/lib/code-links.mjs`, run at the end of a build, does the plate lines).

Code in pages is highlighted with Shiki in a light and a dark theme (`astro.config.mjs`), chosen by the
reader's colour scheme.

Pages with at least five headings and more than 900 words get a contents list on their own.

## Where things are

- Data work: `analysis/<name>/` holds `fetch.py`, `build.py` and `check.py`. Downloads go to `raw/`, which is
  not committed, and `out/provenance.json` records each one. Some folders read another folder's downloads;
  the script says which.
- Share images and icons: `OG=1 npm run build`, `node ../tools/og.mjs`, build again. `scripts/icons.py` makes the icons.

- Look: `src/styles/theme.css` and `src/layouts/Layout.astro`.
- Name, one line, links: `src/site.ts`.
- The video files of the two films are left out of this public copy. They play at
  <https://speyyman.github.io/work/sudan-film/> and <https://speyyman.github.io/work/afghanistan-film/>.
- Vendored files (charts, films, Plate Studio, the chladni library): the `scripts/vendor-*.mjs` scripts.
- `scripts/four-rules-numbers.ts` and `sound-numbers.ts` compute every number the two essays quote.

## Deploying

`.github/workflows/deploy.yml` builds on every push to `main` and force-pushes the built files as one commit to
the public `speyyman/speyyman.github.io` repo, which GitHub Pages serves. It needs the `DEPLOY_KEY` secret
(a write deploy key on that repo).

## Code and data

The code is MIT licensed (see `LICENSE`). It covers the site and every script in `analysis/`. The data files in
`analysis/*/out/` are derived from public sources, and each keeps its source's licence, which the page that uses
it states. Raw downloads are not committed: run a folder's `fetch.py` to get them again.
