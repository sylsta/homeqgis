"""The list of the Home tab: it keeps the names readable, however narrow the panel."""

from qgis.PyQt.QtCore import QEvent, QTimer
from qgis.PyQt.QtWidgets import QHeaderView, QTreeWidget

# Room kept for the names, in average characters ("Living room thermometer", indented):
# less if they are all shorter
NAME_CHARS = 32
STATE_CHARS = 9    # the least left to the state, cut with "…" (whole in its tooltip)


def fit(width, name, state, least_state, extras):
    """What to show in width px. name: px wanted by the names; state: by the states, that
    may be cut down to least_state; extras: [(column, px)…], the first to go first.
    Returns the columns to hide and the width of the state column."""
    hidden = []
    room = width - name - sum(px for _column, px in extras)
    for column, px in extras:
        if room >= state:
            break
        hidden.append(column)
        room += px
    return hidden, min(state, max(room, least_state))


class DeviceTree(QTreeWidget):
    """A list whose first column (names) takes the room left and whose second (states) and
    others are as wide as their content. When that would crush the names, the columns of
    `extras` are hidden in this order, then the states are cut. They come back with the
    room. fit_columns() is to be called when the content changes."""

    def __init__(self, extras, parent=None):
        super().__init__(parent)
        self._extras = extras
        self._later = QTimer(self)   # once the resize is over, and once for several
        self._later.setSingleShot(True)
        self._later.timeout.connect(self.fit_columns)

    def set_up_columns(self):
        """Once the columns are there."""
        header = self.header()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        for column in range(2, self.columnCount()):
            header.setSectionResizeMode(column, QHeaderView.ResizeMode.ResizeToContents)

    def _wanted(self, column):
        """What Qt gives a column resized to its content. (sizeHintForColumn() is
        protected in QTreeView: hence this class.)"""
        return max(self.sizeHintForColumn(column), self.header().sectionSizeHint(column))

    def fit_columns(self):
        character = self.fontMetrics().averageCharWidth()
        extras = [(column, self._wanted(column)) for column in self._extras]
        others = sum(self._wanted(column) for column in range(2, self.columnCount())
                     if column not in self._extras)
        hidden, state = fit(self.viewport().width() - others,
                            min(self._wanted(0), NAME_CHARS * character), self._wanted(1),
                            STATE_CHARS * character, extras)
        for column in self._extras:
            if self.isColumnHidden(column) != (column in hidden):
                self.setColumnHidden(column, column in hidden)
        if self.columnWidth(1) != state:
            self.setColumnWidth(1, state)

    def viewportEvent(self, event):   # noqa: N802 (Qt's name)
        if event.type() == QEvent.Type.Resize:   # (also when a scroll bar comes or goes)
            self._later.start(0)
        return super().viewportEvent(event)
