"""Convert the reviewed World Explorer legal Markdown into the MRTechGG Legal page shells.

Small purpose-built converter (no Markdown library on this PC): handles exactly what the texts use:
frontmatter, the Obsidian nav line, #/##/### headings, paragraphs, '-' lists (2-space nesting),
pipe tables, **bold**, `code`, [text](url), bare URLs and [[wiki-links]].
Usage: python md2legal.py <legal_md_dir> <site_dir>
"""
import html
import re
import sys
from pathlib import Path

BASE = "https://mikexd11.github.io/mrtech-legal/world-explorer/"
WIKI = {  # vault note -> page on the site
    "Privacy Policy": "privacy-en.html", "Privacybeleid": "privacy-nl.html",
    "Terms of Use": "terms-en.html", "Gebruiksvoorwaarden": "terms-nl.html",
}
PAGES = [
    # md file, out file, lang, short title, other-lang file, other-lang label, other-doc file, other-doc label
    ("Privacy Policy.md", "privacy-en.html", "en", "Privacy policy", "privacy-nl.html", "Nederlands", "terms-en.html", "Terms of use"),
    ("Privacybeleid.md", "privacy-nl.html", "nl", "Privacybeleid", "privacy-en.html", "English", "terms-nl.html", "Gebruiksvoorwaarden"),
    ("Terms of Use.md", "terms-en.html", "en", "Terms of use", "terms-nl.html", "Nederlands", "privacy-en.html", "Privacy policy"),
    ("Gebruiksvoorwaarden.md", "terms-nl.html", "nl", "Gebruiksvoorwaarden", "terms-en.html", "English", "privacy-nl.html", "Privacybeleid"),
]
UI = {
    "en": {"skip": "Skip to content", "legal": "Legal", "updated": "Last updated 2026-11-29", "draft_note": "Draft"},
    "nl": {"skip": "Naar de inhoud", "legal": "Juridisch", "updated": "Laatst bijgewerkt 2026-11-29", "draft_note": "Concept"},
}
DRAFT_MARKERS = ("**Draft, not yet in force.**", "**Concept, nog niet van kracht.**")


def inline(text: str) -> str:
    """Escape, then apply code, links, bare URLs, wiki-links and bold, protecting code spans first."""
    slots = []

    def keep(s):
        slots.append(s)
        return f"\x00{len(slots) - 1}\x00"

    text = re.sub(r"`([^`]+)`", lambda m: keep(f"<code>{html.escape(m.group(1), quote=False)}</code>"), text)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
                  lambda m: keep(f'<a href="{html.escape(local(m.group(2)))}">{html.escape(m.group(1), quote=False)}</a>'), text)
    text = re.sub(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]", lambda m: keep(wiki(m.group(1), m.group(2))), text)
    text = re.sub(r"https?://[^\s)<]+[^\s)<.,;:]",
                  lambda m: keep(f'<a href="{html.escape(local(m.group(0)))}">{html.escape(m.group(0), quote=False)}</a>'), text)
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    return re.sub(r"\x00(\d+)\x00", lambda m: slots[int(m.group(1))], text)


def local(url: str) -> str:
    """Links to our own pages become relative, so they also work in a local preview."""
    return url[len(BASE):] if url.startswith(BASE) else url


def wiki(name: str, label: str | None) -> str:
    page = WIKI.get(name.strip())
    text = html.escape((label or name).strip(), quote=False)
    return f'<a href="{page}">{text}</a>' if page else text


def slug(text: str) -> str:
    m = re.match(r"(\d+(?:\.\d+)?)\.?\s", text)
    if m:
        return "s" + m.group(1).replace(".", "-")
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def convert(md: str):
    lines = md.splitlines()
    if lines and lines[0].strip() == "---":  # frontmatter
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
        lines = lines[end + 1:]
    lines = [l for l in lines if not l.startswith("[[World Explorer]]")]  # Obsidian nav line

    title, version, out, used_ids = None, None, [], set()
    i = 0
    para = []

    def flush():
        if para:
            text = " ".join(s.strip() for s in para)
            cls = ' class="draft" role="note"' if text.startswith(DRAFT_MARKERS) else ""
            out.append(f"<p{cls}>{inline(text)}</p>")
            para.clear()

    while i < len(lines):
        line = lines[i]
        if not line.strip():
            flush(); i += 1; continue
        h = re.match(r"(#{1,3}) (.+)", line)
        if h:
            flush()
            level, text = len(h.group(1)), h.group(2).strip()
            if level == 1:
                title = text
            else:
                hid = slug(text)
                while hid in used_ids:
                    hid += "-x"
                used_ids.add(hid)
                out.append(f'<h{level} id="{hid}">{inline(text)}</h{level}>')
            i += 1; continue
        if title and version is None and not out and re.match(r"(Version|Versie) ", line):
            version = inline(line.strip()); i += 1; continue
        if line.lstrip().startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            head, body = rows[0], [r for r in rows[1:] if not all(re.fullmatch(r":?-+:?", c) for c in r)]
            t = ['<div class="table"><table>', "<thead><tr>" + "".join(f'<th scope="col">{inline(c)}</th>' for c in head) + "</tr></thead>", "<tbody>"]
            for r in body:
                assert len(r) == len(head), f"table row width mismatch: {r}"
                t.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
            t.append("</tbody></table></div>")
            out.append("\n".join(t)); continue
        if re.match(r"\s*- ", line):
            flush()
            items = []  # (depth, text)
            while i < len(lines) and (re.match(r"\s*- ", lines[i]) or (lines[i].startswith("  ") and lines[i].strip() and items)):
                m = re.match(r"(\s*)- (.*)", lines[i])
                if m:
                    items.append([len(m.group(1)) // 2, m.group(2)])
                else:  # continuation line of the previous item
                    items[-1][1] += " " + lines[i].strip()
                i += 1
            out.append(render_list(items)); continue
        para.append(line); i += 1
    flush()
    return title, version, "\n".join(out)


def render_list(items):
    html_out, depth = [], -1
    for d, text in items:
        if d > depth:
            html_out.append("<ul>" * (d - depth)); depth = d
        else:
            html_out.append("</li>")
            while depth > d:
                html_out.append("</ul></li>"); depth -= 1
        html_out.append(f"<li>{inline(text)}")
    html_out.append("</li>")
    while depth > 0:
        html_out.append("</ul></li>"); depth -= 1
    html_out.append("</ul>")
    return "".join(html_out)


def page(lang, short, title, version, body, other_lang, other_lang_label, other_doc, other_doc_label, out_name):
    ui = UI[lang]
    other = "nl" if lang == "en" else "en"
    en_file = out_name.replace("-nl", "-en"); nl_file = out_name.replace("-en", "-nl")
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<!-- Draft texts: keep them out of search engines until they're final. -->
<meta name="robots" content="noindex">
<title>{html.escape(short)} · Pocket Hiker · MRTechGG</title>
<meta name="description" content="{html.escape(title)} ({ui['draft_note']})">
<link rel="alternate" hreflang="en" href="{BASE}{en_file}">
<link rel="alternate" hreflang="nl" href="{BASE}{nl_file}">
<link rel="stylesheet" href="../style.css">
</head>
<body>
<a class="skip" href="#main">{ui['skip']}</a>
<header class="top">
  <div class="wrap">
    <a class="brand" href="../index.html">MRTechGG<span>.</span> {ui['legal']}</a>
    <ul class="switch">
      <li><a href="{other_lang}" hreflang="{other}" lang="{other}">{other_lang_label}</a></li>
      <li><a href="{other_doc}">{other_doc_label}</a></li>
    </ul>
  </div>
</header>
<main id="main" class="wrap">
  <p class="kicker">Pocket Hiker</p>
  <h1>{inline(title)}</h1>
  <p class="meta">{version}</p>

  <!-- CONTENT:START (generated from the reviewed Markdown in the vault: Projects/World Explorer/Legal/) -->
{body}
  <!-- CONTENT:END -->
</main>
<footer class="foot">
  <div class="wrap">{ui['updated']} · © MRTechGG · <a href="{other_doc}">{other_doc_label}</a> · <a href="{other_lang}" lang="{other}">{other_lang_label}</a></div>
</footer>
</body>
</html>
"""


def main():
    src, site = Path(sys.argv[1]), Path(sys.argv[2])
    for md_name, out_name, lang, short, ol, oll, od, odl in PAGES:
        title, version, body = convert((src / md_name).read_text(encoding="utf-8"))
        assert title and version and 'class="draft"' in body, f"{md_name}: missing title, version or draft line"
        (site / "world-explorer" / out_name).write_text(
            page(lang, short, title, version, body, ol, oll, od, odl, out_name), encoding="utf-8", newline="\n")
        print(out_name, "ok", len(body), "chars")


if __name__ == "__main__":
    main()
