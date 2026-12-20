#!/usr/bin/env python3
"""Write the old GitHub Pages site as redirections to Read the Docs.

The manual used to be published on https://sylsta.github.io/homeqgis/; it now
lives on https://homeqgis.readthedocs.io/. Installed copies of HomeQGIS 0.3.1
and older links still open the GitHub Pages addresses, so the CI publishes
there, in place of the manual, one small page per page of the manual that
sends the browser to the same page on Read the Docs (keeping any #anchor).

Usage: python3 scripts/pages_redirects.py OUTPUT_DIR
"""

import html
import pathlib
import sys

TARGET = "https://homeqgis.readthedocs.io/en/latest/"
DOCS = pathlib.Path(__file__).resolve().parent.parent / "docs"

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>HomeQGIS user manual — moved</title>
<link rel="canonical" href="{url}">
<meta http-equiv="refresh" content="0; url={url}">
<meta name="robots" content="noindex">
<script>location.replace({url_js} + location.hash);</script>
</head>
<body>
<p>The HomeQGIS user manual has moved to
<a href="{url}">homeqgis.readthedocs.io</a>.</p>
</body>
</html>
"""


def write(out, page, url):
    """Write OUT/page as a redirection to url."""
    path = out / page
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        PAGE.format(url=html.escape(url), url_js='"' + url.replace('"', '\\"') + '"'),
        encoding="utf-8",
    )


def main(out):
    out = pathlib.Path(out)
    # One page per Markdown page (mkdocs.yml: use_directory_urls: false, so
    # docs/robot/clean.md was robot/clean.html); translations (page.fr.md)
    # never were on GitHub Pages.
    for md in sorted(DOCS.rglob("*.md")):
        rel = md.relative_to(DOCS).with_suffix(".html").as_posix()
        if rel.endswith(".fr.html") or rel.startswith("images/"):
            continue
        write(out, rel, TARGET + rel)
    # Any other address (e.g. "/homeqgis/"): the manual's home page.
    write(out, "404.html", TARGET)
    # No Jekyll processing of the pages.
    (out / ".nojekyll").write_text("")


if __name__ == "__main__":
    main(sys.argv[1])
