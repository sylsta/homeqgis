"""With QGIS installed: every command ticked in the settings is in the toolbar."""

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

pytest.importorskip("qgis.core")
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qgis.core import QgsSettings  # noqa: E402
from qgis.PyQt.QtGui import QAction  # noqa: E402  (QGIS has it here with Qt 5 too)
from qgis.PyQt.QtWidgets import QMenu, QToolBar  # noqa: E402
from qgis.testing import start_app  # noqa: E402

app = start_app()

from homeQGIS.plugin_main import ADVANCED_ACTIONS, ValetudoPlugin  # noqa: E402
from homeQGIS.toolbelt.settings import (  # noqa: E402
    KEY_ADVANCED, KEY_TOOLBAR, KEY_TOOLBAR_ORDER, TOOLBAR_CHOICES)


@pytest.fixture
def plugin():
    """What _apply_advanced() and _build_toolbar() use of the plugin; "Show on map" off."""
    keys = set(TOOLBAR_CHOICES) | set(ADVANCED_ACTIONS)
    fake = SimpleNamespace(toolbar=QToolBar(), panel=None)
    fake.act = {key: QAction(key, fake.toolbar) for key in keys}
    fake.menu = QMenu()
    fake.act["map_views"].setMenu(fake.menu)
    fake._build_toolbar = lambda: ValetudoPlugin._build_toolbar(fake)
    settings = QgsSettings()
    yield fake
    for key in (KEY_ADVANCED, KEY_TOOLBAR, KEY_TOOLBAR_ORDER):
        settings.remove(key)


def shown(fake, ticked=None, advanced=False):
    settings = QgsSettings()
    settings.setValue(KEY_ADVANCED, advanced)
    if ticked is not None:
        settings.setValue(KEY_TOOLBAR, ",".join(ticked))
        settings.setValue(KEY_TOOLBAR_ORDER, ",".join(TOOLBAR_CHOICES))
    ValetudoPlugin._apply_advanced(fake)
    return [action.text() for action in fake.toolbar.actions()
            if action.isVisible() and not action.isSeparator()]


@pytest.mark.parametrize("advanced", [False, True])
def test_all_ticked_all_shown(plugin, advanced):
    assert shown(plugin, TOOLBAR_CHOICES, advanced) == list(TOOLBAR_CHOICES)


def test_only_the_ticked_ones(plugin):
    assert shown(plugin, ["live", "pick_rooms"]) == ["live", "pick_rooms"]
    assert shown(plugin, []) == []


def test_default_toolbar(plugin):
    basic = ["status_panel", "offline", "map_views", "pick_rooms", "place_sensor"]
    assert shown(plugin) == basic
    assert shown(plugin, advanced=True) == basic + ["edit_restrictions", "send_restrictions"]
