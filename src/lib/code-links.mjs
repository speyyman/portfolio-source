// Turns "analysis/<folder>/" in a plate's source line (<p class="source">) into a link to that folder in
// the code repository, in the built pages. While the repository is private (site.code is empty) the
// pages are left as they are. This is an integration and not a Markdown plugin because the pages' HTML
// lines are raw HTML, which Astro's Markdown processor passes through untouched.
import { readdir, readFile, writeFile } from 'node:fs/promises'
import { fileURLToPath } from 'node:url'
import { join } from 'node:path'
import { site } from '../site.ts'

const source = /(<p class="source">)([\s\S]*?)(<\/p>)/g
const folder = /analysis\/([a-z0-9-]+)\/?/g

async function* htmlFiles(dir) {
  for (const e of await readdir(dir, { withFileTypes: true })) {
    const path = join(dir, e.name)
    if (e.isDirectory()) yield* htmlFiles(path)
    else if (e.name.endsWith('.html')) yield path
  }
}

export default function codeLinks() {
  return {
    name: 'code-links',
    hooks: {
      'astro:build:done': async ({ dir, logger }) => {
        const repo = site.code.replace(/\/$/, '')
        if (!repo) return
        let changed = 0
        for await (const file of htmlFiles(fileURLToPath(dir))) {
          const html = await readFile(file, 'utf8')
          if (!html.includes('class="source"')) continue
          const out = html.replace(source, (_, open, body, close) =>
            open + body.replace(folder, (m, name, offset) => (body.slice(0, offset).lastIndexOf('<a ') > body.slice(0, offset).lastIndexOf('</a>') ? m : `<a href="${repo}/tree/main/analysis/${name}">${m}</a>`)) + close)
          if (out !== html) {
            await writeFile(file, out)
            changed++
          }
        }
        logger.info(`linked analysis folders on ${changed} pages`)
      },
    },
  }
}
