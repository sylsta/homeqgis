"""Small widgets of the status panel: signal graph, full-screen video, tab badges, a
layout that wraps its widgets like words (rows of buttons), the long jobs in the
strip, and the note a tab shows when it has nothing to show yet."""

import time

from qgis.PyQt.QtCore import QPoint, QPointF, QRect, QRectF, QSize, Qt, pyqtSignal
from qgis.PyQt.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap
from qgis.PyQt.QtWidgets import (QFrame, QHBoxLayout, QLabel, QLayout, QProgressBar,
                                 QPushButton, QSizePolicy, QVBoxLayout, QWidget)

from ..toolbelt import jobs as jobs_module
from ..toolbelt.i18n import tr

SPARK_SECONDS = 600      # the graph shows the last 10 minutes
SPARK_RANGE = (-90, -30)  # dBm, bottom and top of the graph


def badge_icon(base, color="#ef6c00", size=22):
    """base icon with a coloured dot in its top-right corner (tab badge)."""
    pixmap = base.pixmap(size, size)
    if pixmap.isNull():
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(QPen(QColor("white"), 1.5))
    painter.setBrush(QColor(color))
    r = size * 0.36
    painter.drawEllipse(QRectF(size - r - 1, 1, r, r))
    painter.end()
    return QIcon(pixmap)


def signal_color(signal, good, fair, bad):
    """Colour of a dBm value with the Wi-Fi survey thresholds (as in the header)."""
    if signal >= good:
        return "#2e7d32"
    if signal >= fair:
        return "#9e9d24"
    if signal > bad:
        return "#ef6c00"
    return "#c62828"


class Sparkline(QWidget):
    """The last minutes of Wi-Fi signal, as a line with coloured threshold bands."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.samples = []          # [(time.monotonic(), dBm)]
        self.thresholds = (-50, -67, -80)
        self.setMinimumHeight(48)
        self.setMaximumHeight(64)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setToolTip(tr("Wi-Fi signal over the last 10 minutes"))

    def add(self, signal):
        now = time.monotonic()
        self.samples.append((now, signal))
        self.samples = [(t, s) for t, s in self.samples if now - t <= SPARK_SECONDS]
        self.update()

    def clear(self):
        self.samples = []
        self.update()

    def _y(self, signal, rect):
        low, high = SPARK_RANGE
        ratio = (min(high, max(low, signal)) - low) / (high - low)
        return rect.bottom() - ratio * rect.height()

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(self.rect()).adjusted(1, 3, -1, -3)
        good, fair, bad = self.thresholds
        # Background bands: red below "bad", orange, yellow, green above "good".
        bands = [(SPARK_RANGE[0], bad, "#c62828"), (bad, fair, "#ef6c00"),
                 (fair, good, "#9e9d24"), (good, SPARK_RANGE[1], "#2e7d32")]
        for low, high, color in bands:
            top, bottom = self._y(high, rect), self._y(low, rect)
            band = QColor(color)
            band.setAlpha(28)
            painter.fillRect(QRectF(rect.left(), top, rect.width(), bottom - top), band)
        if len(self.samples) < 2:
            painter.setPen(QColor("#9e9e9e"))
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, tr("Waiting for readings…"))
            return
        now = time.monotonic()
        path = QPainterPath()
        for i, (t, s) in enumerate(self.samples):
            x = rect.right() - (now - t) / SPARK_SECONDS * rect.width()
            point = QPointF(x, self._y(s, rect))
            path.moveTo(point) if i == 0 else path.lineTo(point)
        painter.setPen(QPen(QColor(signal_color(self.samples[-1][1], good, fair, bad)), 2))
        painter.drawPath(path)


class VideoWindow(QWidget):
    """The camera picture in its own window, full screen; Esc or a click closes it."""

    def __init__(self, parent=None):
        super().__init__(parent, Qt.WindowType.Window)
        self.setWindowTitle(tr("Valetudo camera"))
        self.setStyleSheet("background-color: black;")
        self.label = QLabel()
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.label)
        self._image = None

    def show_image(self, image):
        self._image = image
        if self.isVisible():
            self.label.setPixmap(QPixmap.fromImage(image).scaled(
                self.label.size(), Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation))

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
        else:
            super().keyPressEvent(event)

    def mouseDoubleClickEvent(self, _event):
        self.close()


class FlowLayout(QLayout):
    """Widgets side by side, going on to the next line when the row is full (the Qt
    "flow layout" example). For any row of buttons of the panel: a QHBoxLayout would keep
    the whole panel at least as wide as the row, even when its tab is not shown (see
    tests/qgis/test_panel_width.py).

    grow(widget…): these take the room left in their row (several share it).
    push_right(widget): when all fit in one row, this one and the next go to its end."""

    def __init__(self, parent=None, spacing=4):
        super().__init__(parent)
        self._items = []
        self._growing = []
        self._pushed = None
        self.setContentsMargins(0, 0, 0, 0)
        self.setSpacing(spacing)

    def grow(self, *widgets):
        self._growing.extend(widgets)

    def push_right(self, widget):
        self._pushed = widget

    def addItem(self, item):   # noqa: N802 (Qt's name)
        self._items.append(item)

    def insertWidget(self, index, widget):   # noqa: N802 (as QBoxLayout's)
        self.addWidget(widget)
        if index >= 0:
            self._items.insert(index, self._items.pop())

    def count(self):
        return len(self._items)

    def itemAt(self, index):   # noqa: N802
        return self._items[index] if 0 <= index < len(self._items) else None

    def takeAt(self, index):   # noqa: N802
        return self._items.pop(index) if 0 <= index < len(self._items) else None

    def expandingDirections(self):   # noqa: N802
        return Qt.Orientation(0)

    def hasHeightForWidth(self):   # noqa: N802
        return True

    def heightForWidth(self, width):   # noqa: N802
        return self._arrange(QRect(0, 0, width, 0), move=False)

    def setGeometry(self, rect):   # noqa: N802
        super().setGeometry(rect)
        self._arrange(rect, move=True)

    def sizeHint(self):   # noqa: N802
        return self.minimumSize()

    def minimumSize(self):   # noqa: N802
        size = QSize()
        for item in self._items:
            size = size.expandedTo(item.minimumSize())
        margins = self.contentsMargins()
        return size + QSize(margins.left() + margins.right(), margins.top() + margins.bottom())

    def _rows(self, width):
        """The items shown, row by row: [[(item, size)…]…]."""
        rows, used = [], 0
        for item in self._items:
            if item.widget() is not None and item.widget().isHidden():
                continue
            hint = item.sizeHint()
            hint.setWidth(max(min(hint.width(), width), item.minimumSize().width()))
            if not rows or used + self.spacing() + hint.width() > width:   # next row
                rows.append([])
                used = -self.spacing()
            rows[-1].append((item, hint))
            used += self.spacing() + hint.width()
        return rows

    def _arrange(self, rect, move):
        """Place the items row by row in rect; returns the height they take."""
        margins = self.contentsMargins()
        area = rect.adjusted(margins.left(), margins.top(), -margins.right(), -margins.bottom())
        rows = self._rows(area.width())
        y = area.y()
        for number, row in enumerate(rows):
            if number:
                y += self.spacing()
            height = max(size.height() for _item, size in row)
            if move:
                self._place(row, area.x(), y, height, area.width(), alone=len(rows) == 1)
            y += height
        return y - rect.y() + margins.bottom()

    def _place(self, row, x, y, height, width, alone):
        """Place a row, its items centred in its height."""
        left = max(0, width - sum(size.width() for _item, size in row)
                   - self.spacing() * (len(row) - 1))   # room left in the row
        growing = sum(item.widget() in self._growing for item, _size in row)
        for item, size in row:
            if item.widget() in self._growing:
                share = left // growing
                size = QSize(size.width() + share, size.height())
                left, growing = left - share, growing - 1
            elif alone and item.widget() is self._pushed:
                x += left
            if isinstance(item.widget(), QFrame) \
                    and item.widget().frameShape() == QFrame.Shape.VLine:
                size = QSize(size.width(), height)   # a separator: as high as the row
            item.setGeometry(QRect(QPoint(x, y + (height - size.height()) // 2), size))
            x += size.width() + self.spacing()


def flowing_strip(strip):
    """The same for a widget's own QHBoxLayout: its FlowLayout, with the same margins."""
    row = strip.layout()
    margins, widgets = row.contentsMargins(), []
    while row.count():
        widget = row.takeAt(0).widget()
        if widget is not None:
            widgets.append(widget)
    QWidget().setLayout(row)   # the only way to take a layout from a widget: it goes with it
    flow = FlowLayout(strip)
    flow.setContentsMargins(margins)
    for widget in widgets:
        flow.addWidget(widget)
    return flow


def flowing(parent, row, right=None):
    """Replace a row of the .ui file (a QHBoxLayout in the layout parent) by a FlowLayout
    of the same widgets; right: see push_right()."""
    flow = FlowLayout()
    while row.count():
        widget = row.takeAt(0).widget()
        if widget is not None:   # (not the spacers)
            flow.addWidget(widget)
    index = parent.indexOf(row)
    parent.removeItem(row)
    row.deleteLater()
    parent.insertLayout(index, flow)
    if right is not None:
        flow.push_right(right)
    widget = parent.parentWidget()
    while widget is not None:   # their layouts may remember the width of the old row
        widget.updateGeometry()
        widget = widget.parentWidget()
    return flow


class JobStrip(QWidget):
    """The long jobs in progress (toolbelt/jobs.py), in the panel's strip: the oldest
    one's name and a small bar (a percentage when it is known, else a busy bar), "+n"
    for the others; all of them in the tooltip. Hidden when none runs. A click opens
    the tab of the job (tabRequested)."""
    tabRequested = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        row = QHBoxLayout(self)
        row.setContentsMargins(2, 0, 2, 0)
        row.setSpacing(4)
        self.label = QLabel()
        self.label.setMaximumWidth(140)
        self.bar = QProgressBar()
        self.bar.setFixedSize(64, 14)
        self.bar.setFormat("%p %")
        font = self.bar.font()
        font.setPointSizeF(max(6.0, font.pointSizeF() * 0.75))
        self.bar.setFont(font)
        self.more = QLabel()
        row.addWidget(self.label)
        row.addWidget(self.bar)
        row.addWidget(self.more)
        self._tab = None
        jobs_module.jobs().changed.connect(self.render)
        self.render()

    def render(self):
        running = jobs_module.jobs().running()
        self.setVisible(bool(running))
        if not running:
            self._tab = None
            return
        job = running[0]
        self._tab = job.get("tab")
        metrics = self.label.fontMetrics()
        self.label.setText(metrics.elidedText(job["text"], Qt.TextElideMode.ElideRight,
                                              self.label.maximumWidth()))
        share = jobs_module.percent(job)
        if share is None:   # how far is not known: a busy bar
            self.bar.setRange(0, 0)
            self.bar.setTextVisible(False)
        else:
            self.bar.setRange(0, 100)
            self.bar.setValue(share)
            self.bar.setTextVisible(True)
        self.more.setText(f"+{len(running) - 1}" if len(running) > 1 else "")
        self.more.setVisible(len(running) > 1)
        self.setToolTip("\n".join(jobs_module.summary(j) for j in running)
                        + ("\n" + tr("Click to open its tab.") if self._tab else ""))

    def mousePressEvent(self, event):
        event.accept()

    def mouseReleaseEvent(self, event):
        # Accepted here: not passed on to the strip, whose click opens the Status tab
        event.accept()
        if self._tab:
            self.tabRequested.emit(self._tab)


class EmptyNote(QFrame):
    """What a tab says when it has nothing to show yet, and the way to change that:
    a short text and, if given, a button (Setup assistant…, Settings…, New…)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("homeqgisEmptyNote")
        self.setFrameShape(QFrame.Shape.StyledPanel)
        layout = QVBoxLayout(self)   # (side by side, the text is cut in a narrow panel)
        layout.setContentsMargins(8, 6, 8, 6)
        self.label = QLabel()
        self.label.setWordWrap(True)
        self.button = QPushButton()
        self.button.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)
        self.button.clicked.connect(self._clicked)
        layout.addWidget(self.label)
        layout.addWidget(self.button, 0, Qt.AlignmentFlag.AlignLeft)
        self._callback = None
        self.setVisible(False)

    def show_note(self, text, button=None, callback=None):
        """Show the note (button: its text, and callback() when it is clicked)."""
        self.label.setText(text)
        self._callback = callback
        self.button.setVisible(bool(button and callback))
        if button:
            self.button.setText(button)
        self.setVisible(True)

    def clear(self):
        self._callback = None
        self.setVisible(False)

    def _clicked(self):
        if self._callback is not None:
            self._callback()
