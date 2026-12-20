"""The user manual: built from docs/ by MkDocs (see mkdocs.yml), copied into the
plugin's doc/ folder by the build, and published on Read the Docs.

open_manual() opens the copy inside the plugin, else (e.g. a development install,
where it is not built) the online one.
"""

import os

from qgis.PyQt.QtCore import QUrl
from qgis.PyQt.QtGui import QDesktopServices

from .paths import PLUGIN_DIR

# Read the Docs serves the default branch (main, the published version) as
# "latest", under the project's language (en).
ONLINE = "https://homeqgis.readthedocs.io/en/latest/"
LOCAL = os.path.join(PLUGIN_DIR, "doc")


def manual_url(page="index.html"):
    path = os.path.join(LOCAL, page)
    if os.path.exists(path):
        return QUrl.fromLocalFile(path)
    return QUrl(ONLINE + page)


def open_manual(page="index.html"):
    """Open a page of the manual (e.g. "home.html") in the system's browser."""
    QDesktopServices.openUrl(manual_url(page))
