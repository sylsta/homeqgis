"""The user manual: built from docs/ by MkDocs (see mkdocs.yml), copied into the
plugin's resources/help/ folder by `make doc`, and published on Read the Docs.

The manual exists in English (at the root of the site) and in French (under fr/,
built by mkdocs-static-i18n from the docs/**/*.fr.md pages). open_manual() opens
the page in the language of the QGIS interface when the manual has it, else in
English; the copy inside the plugin first, else (e.g. a development install,
where it is not built) the online one.
"""

import os

from qgis.PyQt.QtCore import QUrl
from qgis.PyQt.QtGui import QDesktopServices

from .i18n import ui_language
from .paths import PLUGIN_DIR

# Read the Docs: a project per language, the default branch (main, the published
# version) as "latest": /en/latest/, /fr/latest/ (see .readthedocs.yaml).
ONLINE = "https://homeqgis.readthedocs.io/{language}/latest/"
LOCAL = os.path.join(PLUGIN_DIR, "resources", "help")

# Languages the manual is translated into, besides English (the site's root).
# Each one is a sub-folder of the built site, named by its two-letter code.
MANUAL_LANGUAGES = ("fr",)


def _language_prefix():
    """Sub-folder of the site for the QGIS interface language ("fr/"), or ""
    (English, at the root) when the manual is not translated into it."""
    language = ui_language()
    return f"{language}/" if language in MANUAL_LANGUAGES else ""


def manual_url(page="index.html"):
    """URL of a page of the manual (e.g. "home.html"), in the user's language."""
    prefix = _language_prefix()
    # The local copy: the translated page, else the English one (an older
    # build may not hold the translation yet).
    for candidate in (prefix + page, page):
        path = os.path.join(LOCAL, *candidate.split("/"))
        if os.path.exists(path):
            return QUrl.fromLocalFile(path)
    # Online: the project of that language
    return QUrl(ONLINE.format(language=prefix.rstrip("/") or "en") + page)


def open_manual(page="index.html"):
    """Open a page of the manual (e.g. "home.html") in the system's browser."""
    QDesktopServices.openUrl(manual_url(page))
