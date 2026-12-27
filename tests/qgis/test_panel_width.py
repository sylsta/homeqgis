"""With QGIS installed: the panel can be made narrow, in every language, and its rows of
buttons go on to the next line.

A row that does not (a QHBoxLayout with many buttons) keeps the whole panel at least as
wide as itself, even while its tab is hidden: use a FlowLayout (panel/widgets.py)."""

import re
import sys
from pathlib import Path

import pytest

pytest.importorskip("qgis.core")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import qgis.utils  # noqa: E402
from qgis.gui import QgsMapCanvas  # noqa: E402
from qgis.PyQt.QtCore import QRect, QTranslator  # noqa: E402
from qgis.PyQt.QtGui import QAction  # noqa: E402  (QGIS has it here with Qt 5 too)
from qgis.PyQt.QtWidgets import (  # noqa: E402
    QApplication, QHBoxLayout, QMainWindow, QScrollArea, QToolButton, QVBoxLayout, QWidget)
from qgis.testing import start_app  # noqa: E402

app = start_app()

from homeQGIS.panel.widgets import FlowLayout, flowing  # noqa: E402

WIDEST = 320       # px, with a font of this size:
FONT_PX = 12
SCROLL_BAR = 20    # px, beside a page that scrolls
LANGUAGES = ["en"] + sorted(p.stem.rsplit("_", 1)[1]
                            for p in (ROOT / "homeQGIS/resources/i18n").glob("*.qm"))


class Iface:
    """What the panel asks QGIS for."""

    def __init__(self):
        self.canvas, self.window = QgsMapCanvas(), QMainWindow()

    def mapCanvas(self):   # noqa: N802
        return self.canvas

    def mainWindow(self):   # noqa: N802
        return self.window

    def __getattr__(self, name):
        return lambda *args, **kwargs: None


def plugin_actions(parent):
    """The plugin's actions, all available, with their texts (read in plugin_main.py)."""
    from homeQGIS.toolbelt.i18n import tr
    source = (ROOT / "homeQGIS/plugin_main.py").read_text(encoding="utf-8")
    texts = dict(re.findall(r'_new_action\("(\w+)", tr\("([^"]+)"\)', source))
    texts |= dict(re.findall(r'"(\w+)": tr\("([^"]+)"\)', source[source.index("dock_labels ="):]))
    assert {"empty_dock", "mop_wash", "mop_dry", "reboot", "zone"} <= set(texts)
    return {key: QAction(tr(text), parent) for key, text in texts.items()}


@pytest.fixture(params=LANGUAGES)
def panel(request, monkeypatch):
    from homeQGIS.panel.status_panel import ValetudoPanel
    from homeQGIS.toolbelt import jobs, online
    monkeypatch.setattr(qgis.utils, "iface", Iface())
    online.set_offline(True)
    style, font = app.style().objectName(), app.font()
    small = app.font()
    small.setPixelSize(FONT_PX)
    app.setStyle("Fusion")
    app.setFont(small)
    translator = QTranslator()
    if request.param != "en":
        assert translator.load(str(ROOT / f"homeQGIS/resources/i18n/homeqgis_{request.param}.qm"))
        app.installTranslator(translator)
    panel = ValetudoPanel()
    panel.bind_actions(plugin_actions(panel))
    # At its widest: a replay, a cleaning, a long job, a warning, servers in the strip
    panel.history_tab.btn_stop.setVisible(True)
    panel.lbl_job.setText("1 h 38 min · 112 m²")
    for widget in (panel.lbl_job, panel.btn_warning, panel.sep_servers):
        widget.setVisible(True)
    jobs.jobs().start("test", "A job with a rather long name", "camera")
    for _ in range(6):
        button = QToolButton()
        button.setText("Srv")
        panel.strip_layout.insertWidget(
            panel.strip_layout.indexOf(panel.sep_servers) + 1, button)
    panel.box_valetudo.setVisible(True)
    panel.box_valetudo.setCollapsed(False)
    panel.box_valetudo._show_updater({"__class": "ValetudoUpdaterNoUpdateRequiredState"})
    panel.show()
    yield panel
    jobs.jobs().finish("test")
    panel.shutdown()
    panel.deleteLater()
    app.removeTranslator(translator)
    app.setFont(font)
    app.setStyle(style)


def lay_out(panel):
    """Show each tab once: Qt then knows the width of all."""
    for tabs in (panel.server_tabs, panel.tabs, panel.top_tabs):
        for index in range(tabs.count()):
            tabs.setCurrentIndex(index)
            QApplication.processEvents()


def test_the_panel_can_be_narrow(panel):
    lay_out(panel)
    pages = {tabs.widget(i).objectName() or tabs.tabText(i):
             tabs.widget(i).minimumSizeHint().width()
             for tabs in (panel.top_tabs, panel.tabs, panel.server_tabs)
             for i in range(tabs.count())}
    assert panel.minimumSizeHint().width() <= WIDEST, pages


def test_no_page_scrolls_sideways(panel):
    """These do not widen the panel, but would get a horizontal scroll bar."""
    lay_out(panel)
    room = WIDEST - panel.tabs.tabBar().sizeHint().width() - SCROLL_BAR
    wide = {area.widget().objectName() or type(area.widget()).__name__:
            area.widget().minimumSizeHint().width()
            for area in panel.tabs.findChildren(QScrollArea)
            if area.widget() is not None and area.widget().minimumSizeHint().width() > room}
    assert not wide


def test_the_strip_goes_on_to_the_next_line(panel):
    panel.resize(WIDEST, 700)
    QApplication.processEvents()
    shown = [w for w in panel.strip.findChildren(QToolButton) if w.isVisible()]
    assert panel.btn_menu in shown
    assert all(panel.strip.rect().contains(w.geometry()) for w in shown
               if w.parent() is panel.strip)
    assert panel.strip.geometry().bottom() < panel.top_tabs.geometry().top()


def test_the_battery_is_readable_in_the_strip(panel):
    panel._on_attributes([{"__class": "StatusStateAttribute", "value": "cleaning"},
                          {"__class": "BatteryStateAttribute", "level": 100, "flag": "discharging"}])
    bar = panel.bar_battery
    text = bar.format()
    assert text == "100 %" and text in bar.toolTip() and len(bar.toolTip()) > len(text) + 15
    assert bar.fontMetrics().horizontalAdvance(text) < bar.maximumWidth()


def buttons(count, width=50):
    out = []
    for _ in range(count):
        button = QToolButton()
        button.setFixedSize(width, 20)
        out.append(button)
    return out


def test_flow_layout():
    host = QWidget()
    flow, items = FlowLayout(host, spacing=4), buttons(3)
    for item in items:
        flow.addWidget(item)
    host.show()
    flow.push_right(items[2])
    assert flow.minimumSize().width() == 50
    assert (flow.heightForWidth(158), flow.heightForWidth(157), flow.heightForWidth(50)) \
        == (20, 44, 68)
    flow.setGeometry(QRect(0, 0, 200, 20))
    assert [item.x() for item in items] == [0, 54, 150]   # the last one at the end
    flow.setGeometry(QRect(0, 0, 110, 44))
    assert [(item.x(), item.y()) for item in items] == [(0, 0), (54, 0), (0, 24)]


def test_a_growing_widget_takes_the_room_left():
    host = QWidget()
    flow, (first, second) = FlowLayout(host, spacing=4), buttons(2)
    first.setMaximumWidth(1000)
    flow.addWidget(first)
    flow.addWidget(second)
    flow.grow(first)
    host.show()
    flow.setGeometry(QRect(0, 0, 200, 20))
    assert (first.width(), second.x()) == (146, 150)


def test_flowing_replaces_a_row():
    host = QWidget()
    column, row, items = QVBoxLayout(host), QHBoxLayout(), buttons(2)
    column.addWidget(QToolButton())
    column.addLayout(row)
    row.addWidget(items[0])
    row.addStretch(1)
    row.addWidget(items[1])
    flow = flowing(column, row)
    assert column.count() == 2 and column.itemAt(1).layout() is flow
    assert [flow.itemAt(i).widget() for i in range(flow.count())] == items
