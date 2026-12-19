"""HomeQGIS in QGIS's search bar (the locator, Ctrl+K, bottom left).

Type a few letters of what you want: a command ("dock", "wash mops", "offline"), a
room or a room group to clean ("kitchen"), or a tab of the panel to open
("camera"). Enter runs it. With the prefix "hqg " only HomeQGIS answers.

The plugin gives the entries (ValetudoPlugin.locator_entries) and runs the chosen one
(ValetudoPlugin.run_locator_entry); this filter only matches them against what is
typed: every word typed must appear (case and accents ignored), and entries whose
words start with it come first.
"""

import unicodedata

from qgis.core import QgsLocatorFilter, QgsLocatorResult

from ..toolbelt.i18n import tr
from ..toolbelt.settings import PLUGIN_NAME

PREFIX = "hqg"   # QGIS wants at least 3 letters for a plugin's prefix


def normalize(text):
    """Lower case, without accents: "Cuisine Été" -> "cuisine ete"."""
    text = unicodedata.normalize("NFKD", str(text).casefold())
    return "".join(c for c in text if not unicodedata.combining(c))


def score(query, title, keywords=""):
    """0 when a word of the query is missing, else higher for better matches (≤ 1)."""
    words = normalize(query).split()
    if not words:
        return 0.0
    title_n, haystack = normalize(title), normalize(f"{title} {keywords}")
    if not all(word in haystack for word in words):
        return 0.0
    title_words = title_n.split()
    starts = sum(any(t.startswith(w) for t in title_words) for w in words)
    value = 0.4 + 0.4 * starts / len(words)
    if title_n.startswith(words[0]):
        value += 0.2
    return min(value, 1.0)


class HomeLocatorFilter(QgsLocatorFilter):
    def __init__(self, plugin):
        super().__init__()
        self.plugin = plugin

    def clone(self):
        return HomeLocatorFilter(self.plugin)

    def name(self):
        return "homeqgis"

    def displayName(self):
        return PLUGIN_NAME

    def prefix(self):
        return PREFIX

    def flags(self):
        # Quick, and run in the main thread: it reads the plugin's actions and panel.
        return QgsLocatorFilter.Flag.FlagFast

    def fetchResults(self, string, context, feedback):
        if not string or not string.strip():
            return
        for entry in self.plugin.locator_entries():
            if feedback is not None and feedback.isCanceled():
                return
            value = score(string, entry["title"], entry.get("keywords", ""))
            if not value:
                continue
            result = QgsLocatorResult()
            result.filter = self
            result.displayString = entry["title"]
            result.description = entry.get("description", "")
            result.group = entry.get("group", "")
            result.score = value
            if entry.get("icon") is not None:
                result.icon = entry["icon"]
            if hasattr(result, "setUserData"):
                result.setUserData(entry["data"])
            else:   # (older QGIS: a plain attribute)
                result.userData = entry["data"]
            self.resultFetched.emit(result)

    def triggerResult(self, result):
        data = result.userData() if callable(result.userData) else result.userData
        if data:
            self.plugin.run_locator_entry(data)


def groups():
    return {"commands": tr("Commands"), "rooms": tr("Clean a room"),
            "tabs": tr("Panel tabs")}
