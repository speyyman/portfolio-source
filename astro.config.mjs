import { defineConfig } from 'astro/config'
import mdx from '@astrojs/mdx'
import react from '@astrojs/react'
import codeLinks from './src/lib/code-links.mjs'

export default defineConfig({
  site: 'https://speyyman.github.io',
  trailingSlash: 'always',
  integrations: [mdx(), react(), codeLinks()],
  markdown: {
    // Both themes are emitted as CSS variables; theme.css picks one by colour scheme.
    shikiConfig: { themes: { light: 'github-light', dark: 'github-dark' }, defaultColor: false },
  },
  // Old pages that no longer exist on their own. Pieces redirect from their own routes, and the pages
  // merged into others are stubs built from src/data/moved.ts.
  redirects: { '/uses/': '/about/', '/hire/': '/about/', '/writing/': '/essays/', '/media/': '/films/' },
})
