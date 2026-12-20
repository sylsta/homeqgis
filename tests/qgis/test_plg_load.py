"""With QGIS installed: the plugin's package imports and offers classFactory."""

import sys
from pathlib import Path

import pytest

pytest.importorskip("qgis.core")
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


def test_class_factory():
    import homeQGIS

    assert callable(homeQGIS.classFactory)


def test_main_module_imports():
    from homeQGIS import plugin_main

    assert hasattr(plugin_main, "ValetudoPlugin")
