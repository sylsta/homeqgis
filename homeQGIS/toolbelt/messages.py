"""The plugin's recent messages, listed by the ⚠ of the panel's strip.

What goes in:
- every message HomeQGIS shows in QGIS's message bar (watch_message_bar: the bar's
  widgetAdded signal, for the items titled with the plugin's name), whatever code
  pushed it;
- every problem the panel raises (a worn consumable, the dock, the robot's clock…:
  StatusPanel._set_problem), with the tab where it is seen.

The last MAX_MESSAGES are kept for the QGIS session (not saved). Warnings and errors
not yet seen make the ⚠ show; opening its list marks them seen.
"""

import re
from collections import deque

from qgis.PyQt.QtCore import QDateTime, QObject, pyqtSignal
from qgis.core import Qgis

MAX_MESSAGES = 20
ALERTS = ("warning", "critical")


def level_name(level):
    """Qgis.MessageLevel -> "info", "success", "warning" or "critical"."""
    return {Qgis.MessageLevel.Success: "success", Qgis.MessageLevel.Warning: "warning",
            Qgis.MessageLevel.Critical: "critical"}.get(level, "info")


def plain(text):
    """The text of a message without its HTML (links, bold…), on one line."""
    text = re.sub(r"<br\s*/?>", " ", str(text or ""), flags=re.I)
    text = re.sub(r"<[^>]+>", "", text)
    return " ".join(text.replace("&nbsp;", " ").replace("&amp;", "&").split())


class MessageLog(QObject):
    changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._entries = deque(maxlen=MAX_MESSAGES)
        self._unseen = 0   # warnings and errors added since the list was last opened

    def add(self, text, level="info", tab=None):
        """A message: level "info", "success", "warning" or "critical"; tab: the panel's
        tab that shows its subject (opened when it is clicked in the list), or None."""
        text = plain(text)
        if not text:
            return
        latest = self._entries[0] if self._entries else None
        if latest and latest["text"] == text and latest["level"] == level:
            latest["time"] = QDateTime.currentDateTime()   # the same again: one line
            latest["count"] += 1
        else:
            self._entries.appendleft({"time": QDateTime.currentDateTime(), "text": text,
                                      "level": level, "tab": tab, "count": 1})
        if level in ALERTS:
            self._unseen += 1
        self.changed.emit()

    def entries(self):
        """Newest first: dicts with time (QDateTime), text, level, tab, count."""
        return list(self._entries)

    def unseen_alerts(self):
        return self._unseen

    def mark_seen(self):
        if self._unseen:
            self._unseen = 0
            self.changed.emit()

    def clear(self):
        self._entries.clear()
        self._unseen = 0
        self.changed.emit()


_log = None


def log():
    """The plugin's message log (one for the QGIS session)."""
    global _log
    if _log is None:
        _log = MessageLog()
    return _log


def watch_message_bar(bar, title):
    """Log what is pushed to QGIS's message bar under this title (the plugin's name).
    Returns the connected slot, to disconnect it when the plugin is unloaded."""
    def on_item(item):
        try:
            if item.title() == title:
                log().add(item.text(), level_name(item.level()))
        except (AttributeError, RuntimeError):   # an item without them, or already gone
            pass

    bar.widgetAdded.connect(on_item)
    return on_item
