"""A search box at the top of HomeQGIS's settings page: type "volume" or "ffmpeg" and
the page opens the tab where it is, unfolds its section, scrolls to it and marks it.

QGIS's own search box (top left of Settings › Options) also finds texts of this page
(QgsOptionsDialogBase registers every page's widgets when the dialog is shown), but it
cannot open the tabs inside the page: a match on another tab stays out of sight. This
one does, and counts the matches of each tab in its title.

What is searched: the texts of labels, check boxes, buttons and group titles, and the
tooltips and placeholder texts of every visible widget. Every word typed must be found
(case and accents ignored). The matches are marked with a dynamic property styled by a
style sheet set on the page while searching, so the widgets' own style sheets are left
alone (and QGIS's highlight, which sets them, too).
"""

import re
import unicodedata

from qgis.PyQt.QtCore import QEvent, Qt, QTimer
from qgis.PyQt.QtWidgets import (QAbstractButton, QAbstractItemView, QAbstractSpinBox,
                                 QComboBox, QGroupBox, QHBoxLayout, QLabel, QLineEdit,
                                 QScrollArea, QToolButton, QWidget)
from qgis.gui import QgsFilterLineEdit

from ..toolbelt.i18n import tr

MIN_LENGTH = 2          # letters typed before searching
DELAY_MS = 200          # typing pause before searching
PROPERTY = "homeqgisMatch"
STYLE = (f'*[{PROPERTY}="yes"] {{ background-color: rgba(255, 213, 79, 110); }}'
         f'*[{PROPERTY}="current"] {{ background-color: rgba(255, 160, 0, 170); }}')


def normalize(text):
    """Lower case, without accents nor HTML, on one line."""
    text = re.sub(r"<[^>]+>", " ", str(text or ""))
    text = unicodedata.normalize("NFKD", text.replace("&nbsp;", " ").casefold())
    return " ".join("".join(c for c in text if not unicodedata.combining(c)).split())


def texts_of(widget):
    """What a widget shows or explains, as one searchable string."""
    parts = [widget.toolTip()]
    if isinstance(widget, QLabel):
        parts.append(widget.text())
    elif isinstance(widget, QAbstractButton):
        parts.append(widget.text())
    elif isinstance(widget, QGroupBox):
        parts.append(widget.title())
    if isinstance(widget, QLineEdit):
        parts.append(widget.placeholderText())
    return normalize(" ".join(p for p in parts if p))


def matches(query, text):
    words = normalize(query).split()
    return bool(words) and all(word in text for word in words)


class SettingsSearch(QWidget):
    """The search box and its "2 / 7 ▲ ▼" for a settings page made of tabs."""

    def __init__(self, tabs, page, parent=None):
        super().__init__(parent)
        self.tabs, self.page = tabs, page
        self._matches = []      # [(tab index, widget)] in tab, then page order
        self._current = -1
        self._titles = {}       # tab page -> its title before the counts were added
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 4)
        self.edit = QgsFilterLineEdit()
        self.edit.setShowSearchIcon(True)
        self.edit.setPlaceholderText(tr("Search the settings (e.g. volume, ffmpeg, token)…"))
        self.edit.setToolTip(tr("Opens the tab where it is and marks it. Enter: the next "
                                "one; Shift+Enter: the previous one; Escape: clear."))
        layout.addWidget(self.edit, 1)
        self.lbl_count = QLabel()
        layout.addWidget(self.lbl_count)
        self.buttons = []
        for text, tip, step in (("▲", tr("Previous"), -1), ("▼", tr("Next"), 1)):
            button = QToolButton()
            button.setText(text)
            button.setToolTip(tip)
            button.setAutoRaise(True)
            button.clicked.connect(lambda _=False, s=step: self.go(self._current + s))
            layout.addWidget(button)
            self.buttons.append(button)
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(DELAY_MS)
        self._timer.timeout.connect(self.search)
        self.edit.textChanged.connect(lambda *_: self._timer.start())
        self.edit.installEventFilter(self)   # Enter, Shift+Enter, Escape (eventFilter)
        self._show_count()

    # -- searching ---------------------------------------------------------------------

    def search(self):
        self._unmark()
        query = self.edit.text().strip()
        self._matches, self._current = [], -1
        if len(query) >= MIN_LENGTH:
            for index in range(self.tabs.count()):
                tab = self.tabs.widget(index)
                for widget in tab.findChildren(QWidget):
                    if self._shown(widget, tab) and matches(query, texts_of(widget)):
                        self._matches.append((index, widget))
        self._mark()
        if self._matches:
            # the first match on the tab shown, else the first one
            here = [i for i, (tab, _w) in enumerate(self._matches)
                    if tab == self.tabs.currentIndex()]
            self.go(here[0] if here else 0)
        self._show_count()

    @staticmethod
    def _shown(widget, tab):
        """Not hidden on purpose (a row of a capability the robot lacks…): the widget
        and its parents up to the tab (a folded section does not hide its widgets); and
        not a piece of another widget (the clear button of a field, a list's
        scrollbars…)."""
        parent = widget.parentWidget()
        if widget.isHidden():
            return False
        while parent is not None and parent is not tab:
            if parent.isHidden() or isinstance(parent, (QLineEdit, QAbstractSpinBox,
                                                        QComboBox, QAbstractItemView)):
                return False
            parent = parent.parentWidget()
        return True

    def go(self, position):
        """Show match number position (wrapping): its tab, its section, scrolled to."""
        if not self._matches:
            return
        if 0 <= self._current < len(self._matches):
            self._set_property(self._matches[self._current][1], "yes")
        self._current = position % len(self._matches)
        index, widget = self._matches[self._current]
        self.tabs.setCurrentIndex(index)
        parent = widget.parentWidget()
        while parent is not None and parent is not self.page:   # unfold its sections
            if hasattr(parent, "setCollapsed") and hasattr(parent, "isCollapsed") \
                    and parent.isCollapsed():
                parent.setCollapsed(False)
            parent = parent.parentWidget()
        self._set_property(widget, "current")
        QTimer.singleShot(0, lambda w=widget: self._scroll_to(w))   # once laid out
        self._show_count()

    @staticmethod
    def _scroll_to(widget):
        try:
            parent = widget.parentWidget()
            while parent is not None and not isinstance(parent, QScrollArea):
                parent = parent.parentWidget()
            if parent is not None:
                parent.ensureWidgetVisible(widget, 20, 40)
        except RuntimeError:   # the widget went away meanwhile
            pass

    # -- marking -----------------------------------------------------------------------

    @staticmethod
    def _set_property(widget, value):
        try:
            widget.setProperty(PROPERTY, value)
            widget.style().unpolish(widget)
            widget.style().polish(widget)
            widget.update()
        except RuntimeError:
            pass

    def _mark(self):
        counts = {}
        for index, widget in self._matches:
            self._set_property(widget, "yes")
            counts[index] = counts.get(index, 0) + 1
        for index in range(self.tabs.count()):
            page = self.tabs.widget(index)
            title = self._titles.setdefault(page, self.tabs.tabText(index))
            self.tabs.setTabText(index, f"{title} ({counts[index]})" if index in counts
                                 else title)
        self.page.setStyleSheet(STYLE if self._matches else "")

    def _unmark(self):
        for _index, widget in self._matches:
            self._set_property(widget, None)
        for index in range(self.tabs.count()):
            page = self.tabs.widget(index)
            if page in self._titles:
                self.tabs.setTabText(index, self._titles[page])
        self.page.setStyleSheet("")

    def _show_count(self):
        query = self.edit.text().strip()
        found = len(self._matches)
        if len(query) < MIN_LENGTH:
            self.lbl_count.setText("")
        elif not found:
            self.lbl_count.setText(tr("Not found"))
        else:
            self.lbl_count.setText(f"{self._current + 1} / {found}")
        for button in self.buttons:
            button.setEnabled(found > 1)

    def _on_return(self):
        if self._timer.isActive():   # typed and Enter at once: search first
            self._timer.stop()
            self.search()
        else:
            self.go(self._current + 1)

    def eventFilter(self, obj, event):   # noqa: N802 (Qt's name)
        """In the box: Enter, the next match; Shift+Enter, the previous one (both kept
        from the Settings window, whose OK button Enter would press); Escape clears the
        box (instead of closing the window) while it holds a text."""
        if obj is self.edit and event.type() == QEvent.Type.KeyPress:
            if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                if event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
                    self.go(self._current - 1)
                else:
                    self._on_return()
                return True
            if event.key() == Qt.Key.Key_Escape and self.edit.text():
                self.edit.clear()
                return True
        return super().eventFilter(obj, event)
