"""With QGIS installed: the names of the Home list stay readable in a narrow panel."""

import sys
from pathlib import Path

import pytest

pytest.importorskip("qgis.core")
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qgis.PyQt.QtWidgets import QApplication, QTreeWidgetItem  # noqa: E402
from qgis.testing import start_app  # noqa: E402

app = start_app()

from homeQGIS.home.device_tree import DeviceTree, fit  # noqa: E402


def test_what_gives_way_first():
    extras = [(4, 30), (2, 90), (3, 60)]
    assert fit(500, 150, 100, 50, extras) == ([], 100)
    assert fit(429, 150, 100, 50, extras) == ([4], 100)
    assert fit(399, 150, 100, 50, extras) == ([4, 2], 100)
    assert fit(250, 150, 100, 50, extras) == ([4, 2, 3], 100)
    assert fit(220, 150, 100, 50, extras) == ([4, 2, 3], 70)    # the state is cut…
    assert fit(100, 150, 100, 50, extras) == ([4, 2, 3], 50)    # …down to this


@pytest.fixture
def tree():
    tree = DeviceTree([4, 2, 3])
    tree.setHeaderLabels(["Device", "State", "24 h", "Battery", "Link", ""])
    tree.set_up_columns()
    room = QTreeWidgetItem(tree, ["Living room (1)", "21.7 °C · 46 %"])
    QTreeWidgetItem(room, ["Living room thermometer", "21.7 °C · 46.5 %", "~~~~~~~~~~~",
                           "87 % (~28 w)", "155"])
    room.setExpanded(True)
    tree.show()
    yield tree
    tree.deleteLater()


def shown(tree, width):
    tree.resize(width, 200)
    for _ in range(3):
        QApplication.processEvents()
    return [c for c in range(tree.columnCount()) if not tree.isColumnHidden(c)]


def test_the_names_keep_their_room(tree):
    assert shown(tree, 900) == [0, 1, 2, 3, 4, 5]
    name = min(tree._wanted(0), 32 * tree.fontMetrics().averageCharWidth())
    for width in range(900, 390, -30):
        columns = shown(tree, width)
        assert tree.columnWidth(0) >= min(name, width // 2), (width, columns)
        assert sum(tree.columnWidth(c) for c in columns) <= tree.viewport().width()
    assert 4 not in columns
    assert shown(tree, 900) == [0, 1, 2, 3, 4, 5]   # they come back
