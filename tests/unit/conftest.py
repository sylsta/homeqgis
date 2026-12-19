"""Stand-ins for the qgis modules, so that the plugin's pure functions can be imported
and tested without QGIS. Only what those modules need at import time is provided."""

import sys
import types
from pathlib import Path

# The repository root, so that "import homeQGIS" works
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


class _Meta(type):
    """Class-level attributes too (Qt.ItemDataRole.UserRole, QMetaType.Type.QString…)."""

    def __getattr__(cls, name):
        if name.startswith("__"):
            raise AttributeError(name)
        return _stand_in(name)

    def __iter__(cls):
        return iter(())

    def __or__(cls, other):
        return cls

    __ror__ = __or__


class _Anything(metaclass=_Meta):
    """Any attribute, any call: enough for class bodies and constants at import."""

    def __init__(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        return _Anything()

    def __call__(self, *args, **kwargs):
        return _Anything()

    def __iter__(self):
        return iter(())

    def __or__(self, other):
        return self

    __ror__ = __or__


def _stand_in(name):
    return _Meta(name, (_Anything,), {})


def _module(name, **attributes):
    module = types.ModuleType(name)
    module.__dict__.update(attributes)
    module.__getattr__ = _stand_in
    sys.modules.setdefault(name, module)
    return sys.modules[name]


try:   # the real QGIS when there is one
    import qgis.core  # noqa: F401
except ImportError:
    for name in ("qgis", "qgis.PyQt", "qgis.PyQt.QtCore", "qgis.PyQt.QtGui",
                 "qgis.PyQt.QtWidgets", "qgis.PyQt.QtNetwork", "qgis.PyQt.QtSvg", "qgis.PyQt.QtXml",
                 "qgis.PyQt.uic", "qgis.core", "qgis.gui", "qgis.processing",
                 "qgis.utils"):
        _module(name)
