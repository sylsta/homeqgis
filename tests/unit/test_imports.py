"""Every module of the plugin imports (with the stand-ins of conftest.py where QGIS is
not installed): catches a wrong relative import or a module moved without its users."""

import importlib
import pkgutil

import homeQGIS


def test_every_module_imports():
    failed = []
    for module in pkgutil.walk_packages(homeQGIS.__path__, "homeQGIS."):
        try:
            importlib.import_module(module.name)
        except Exception as exc:  # report them all, not just the first one
            failed.append(f"{module.name}: {type(exc).__name__}: {exc}")
    assert not failed, "\n".join(failed)
