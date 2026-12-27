"""With QGIS installed: an empty tick box shows in a dark theme (Fusion style)."""

import sys
from pathlib import Path

import pytest

pytest.importorskip("qgis.core")
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qgis.PyQt.QtCore import Qt  # noqa: E402
from qgis.PyQt.QtGui import QColor, QPalette  # noqa: E402
from qgis.PyQt.QtWidgets import (  # noqa: E402
    QCheckBox, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget)
from qgis.testing import start_app  # noqa: E402

app = start_app()

from homeQGIS.toolbelt.theme import show_boxes  # noqa: E402

DARK = {"Window": "#2a2e32", "WindowText": "#fcfcfc", "Base": "#1b1e20", "Text": "#fcfcfc",
        "Button": "#31363b", "ButtonText": "#fcfcfc"}


@pytest.fixture
def dark():
    style, before = app.style().objectName(), QPalette(app.palette())
    app.setStyle("Fusion")
    palette = QPalette()
    for role, color in DARK.items():
        palette.setColor(getattr(QPalette.ColorRole, role), QColor(color))
    app.setPalette(palette)
    yield
    app.setPalette(before)
    app.setStyle(style)


def lightest(widget):
    """The lightest pixel of a widget without text: the outline of its box."""
    image = widget.grab().toImage()
    return max(image.pixelColor(x, y).lightness() for x in range(image.width())
               for y in range(image.height()))


def build():
    root, tree = QWidget(), QTreeWidget()
    box = QCheckBox(root)
    layout = QVBoxLayout(root)
    layout.addWidget(box)
    layout.addWidget(tree)
    tree.setHeaderHidden(True)
    tree.setFrameShape(QTreeWidget.Shape.NoFrame)
    tree.setRootIsDecorated(False)
    QTreeWidgetItem(tree).setCheckState(0, Qt.CheckState.Unchecked)
    root.resize(200, 200)
    root.show()
    return root, box, tree


def test_empty_boxes_show_in_a_dark_theme(dark):
    root, box, tree = build()
    assert lightest(box) < 80 and lightest(tree.viewport()) < 80   # Fusion's: hidden
    show_boxes(root, tree)
    assert lightest(box) > 120 and lightest(tree.viewport()) > 120


def test_a_light_theme_is_left_alone():
    root, box, tree = build()
    before = box.palette().color(QPalette.ColorRole.Window)
    show_boxes(root, tree)
    assert box.palette().color(QPalette.ColorRole.Window) == before
