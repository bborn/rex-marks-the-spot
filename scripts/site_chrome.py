#!/usr/bin/env python3
"""Give every page on the website the same header, footer, fonts and archive note.

    python3 scripts/site_chrome.py          # rewrite docs/**/*.html in place

Run it after adding a page or changing the menu. Safe to run again and again.
Pages with their own full-screen layout (storyboard viewers, feedback admin,
redirects) only get the stylesheet version.

The version on css and js links changes when those files change. Without it,
visitors keep an old copy for hours after a release. So run this after any
change to docs/css or docs/js too.
"""
import hashlib
import re
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"
GITHUB = "https://github.com/bborn/rex-marks-the-spot"
MENU = [("index.html", "Home"), ("tech.html", "How it's made"), ("experiments.html", "What works"),
        ("characters.html", "Characters"), ("blog/index.html", "Blog"), ("archive.html", "Archive")]
FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Bagel+Fat+One&family=Instrument+Sans:wght@400;500;600;700'
         '&display=swap" rel="stylesheet">')
# Older pages, with the date their content is from.
ARCHIVE = {"production.html": "February to May 2026", "environments.html": "February 2026",
           "character-concepts.html": "February 2026", "storyboards/index.html": "February 2026"}
CURRENT_POSTS_FROM = "2026-12"


def header(root, active):
    items = "\n".join(
        f'                <li><a href="{root}{href}"{" class=\"active\" aria-current=\"page\"" if href == active else ""}>{label}</a></li>'
        for href, label in MENU)
    return f'''<header class="site-header">
        <nav class="nav-container" aria-label="Main">
            <a href="{root}index.html" class="logo"><span class="logo-text">Rex Marks The Spot</span></a>
            <button class="mobile-menu-toggle" aria-label="Menu" aria-expanded="false">
                <span></span><span></span><span></span>
            </button>
            <ul class="nav-links">
{items}
            </ul>
        </nav>
    </header>'''


def footer(root):
    return f'''<footer class="site-footer">
        <div class="container">
            <div class="footer-content">
                <p class="footer-tagline">Fairy Dinosaur Date Night is a movie in progress by Bruno Bornsztein.</p>
                <nav class="footer-nav" aria-label="Footer">
                    <a href="{root}about.html">About</a>
                    <a href="{GITHUB}">GitHub</a>
                    <a href="https://twitter.com/rex_the_movie">Twitter/X</a>
                    <a href="{GITHUB}/blob/main/CONTRIBUTING.md">Help make it</a>
                    <a href="{root}wip.html">Every asset</a>
                </nav>
                <p class="footer-copyright">&copy; 2026 Bruno Bornsztein. The code is open source. The story, characters and film are not.</p>
            </div>
        </div>
    </footer>'''


def versioned(html):
    def add(match):
        version = hashlib.sha256((DOCS / match[2]).read_bytes()).hexdigest()[:8]
        return f'{match[1]}{match[2]}?v={version}"'
    return re.sub(r'((?:href|src)="(?:\.\./)*)((?:css|js)/[\w-]+\.(?:css|js))(?:\?v=\w+)?"', add, html)


def main():
    for path in sorted(DOCS.rglob("*.html")):
        original = path.read_text()
        html = versioned(original)
        if html != original:
            path.write_text(html)
        if '<header class="site-header">' not in html:
            continue
        rel = path.relative_to(DOCS).as_posix()
        root = "../" * rel.count("/")
        active = "blog/index.html" if rel.startswith("blog/") else "archive.html" if rel in ARCHIVE else rel
        note = ""
        posted = re.search(r'<time datetime="(\d{4}-\d{2})[^"]*">([^<]+)</time>', html)
        if rel in ARCHIVE:
            note = ARCHIVE[rel]
        elif rel.startswith("blog/posts/") and posted and posted[1] < CURRENT_POSTS_FROM:
            note = posted[2]
        html = re.sub(r'\n    <p class="archive-note">.*?</p>', "", html, flags=re.S)
        banner = (f'\n    <p class="archive-note">From the archive: {note}. I work differently now. '
                  f'<a href="{root}experiments.html">See what works today</a></p>') if note else ""
        html = re.sub(r'<header class="site-header">.*?</header>', lambda _: header(root, active) + banner, html, count=1, flags=re.S)
        html = re.sub(r'<footer class="site-footer">.*?</footer>', lambda _: footer(root), html, count=1, flags=re.S)
        html = re.sub(r'<link href="https://fonts\.googleapis\.com/css2[^>]*>', lambda _: FONTS, html)
        path.write_text(html)
        print(rel, "(archive)" if note else "")


if __name__ == "__main__":
    main()
