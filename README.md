# MRTech Legal

Static legal pages for MRTech apps, served by GitHub Pages from the public repo
`Mikexd11/mrtech-legal` at https://mikexd11.github.io/mrtech-legal/.

| Path | Page |
|---|---|
| `index.html` | List of all documents |
| `world-explorer/privacy-en.html`, `privacy-nl.html` | World Explorer privacy policy |
| `world-explorer/terms-en.html`, `terms-nl.html` | World Explorer terms of use (refunds included) |
| `style.css` | Shared style, MRTech colours, light/dark via `prefers-color-scheme` |
| `.nojekyll` | Tells Pages to serve the files as they are |

Plain HTML and CSS, no JavaScript, no external fonts or trackers (a privacy page
shouldn't leak readers' IPs to a font CDN).

The World Explorer app links to these exact file names
(`feature/auth/LegalLinks.kt`). Don't rename them without changing the app.

## Updating a document

1. Edit the final Markdown in the vault (`Projects/World Explorer/Legal/`), reviewed by Kevin.
2. Replace everything between `<!-- CONTENT:START -->` and `<!-- CONTENT:END -->` in the
   matching page with the HTML of that text, and set the "Last updated" date.
3. Commit, push to `main`; Pages publishes in about a minute.

Status: scaffold only (phase 1). Not pushed; the GitHub repo doesn't exist yet.
