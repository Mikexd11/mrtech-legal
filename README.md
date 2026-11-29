# MRTechGG Legal

Static legal pages for MRTechGG apps, served by GitHub Pages from the public repo
`Mikexd11/mrtech-legal` at https://mikexd11.github.io/mrtech-legal/.

| Path | Page |
|---|---|
| `index.html` | List of all documents |
| `world-explorer/privacy-en.html`, `privacy-nl.html` | Pocket Hiker privacy policy |
| `world-explorer/terms-en.html`, `terms-nl.html` | Pocket Hiker terms of use (refunds included) |
| `style.css` | Shared style, MRTechGG colours, light/dark via `prefers-color-scheme` |
| `.nojekyll` | Tells Pages to serve the files as they are |

Plain HTML and CSS, no JavaScript, no external fonts or trackers (a privacy page
shouldn't leak readers' IPs to a font CDN).

The Pocket Hiker app links to these exact file names
(`feature/auth/LegalLinks.kt`). Don't rename them without changing the app.

## Updating a document

1. Edit the final Markdown in the vault (`Projects/World Explorer/Legal/`), reviewed by Kevin.
2. Run `tools/md2legal.py` (below); it rewrites the four pages between `<!-- CONTENT:START -->` and `<!-- CONTENT:END -->`
3. Commit, push to `main`; Pages publishes in about a minute.

Status: draft texts (reviewed by Kevin 2026-11-28), marked `noindex` and "not yet in force".
Since 2026-11-29 (b860c23) the pages name the app **Pocket Hiker** (formerly World Explorer). The
folder stays `world-explorer/` on purpose: the app's links point at those URLs.
Since 2026-11-29 the visible company name is **MRTechGG** (formerly MRTech). The repo name
`mrtech-legal`, its URL and this folder keep the old lowercase name on purpose (links already point there).
Pages are generated from the Markdown with `tools/md2legal.py` (run it with Blender's Python:
`python.exe -I tools/md2legal.py "<vault>/Projects/World Explorer/Legal" .`). Edit the Markdown, not the HTML.
