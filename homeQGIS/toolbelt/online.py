"""Stay offline: a switch that stops every network call of the plugin (away from home),
except to the parts kept in the settings.

The parts:
- "robot": the robot (Valetudo, live map, camera, its SSH: Wi-Fi recorder, boot, reboot);
- "home": Home Assistant (Home tab, its frame in the Status tab, sensors on the map);
- "servers": the other servers (their frames, web, SSH, remote desktop, Wake-on-LAN,
  Kodi, the Raspberry Pi's Wi-Fi maps).

Whatever is stored locally (map layers, history, insights, recordings) keeps working.
The switch is kept between QGIS sessions.
"""

from qgis.PyQt.QtCore import QObject, pyqtSignal
from qgis.core import QgsSettings

KEY_OFFLINE = "valetudo/offline"             # the switch
KEY_OFFLINE_KEEP = "valetudo/offline_keep"   # parts still reached while offline (comma-separated)
KEY_OFFLINE_AT_START = "valetudo/offline_at_start"   # QGIS starts with the switch on
PARTS = ("robot", "home", "servers")


class _Switch(QObject):
    changed = pyqtSignal(bool)   # offline


_switch = None


def switch():
    """The object whose changed(offline) signal says when the switch (or the parts kept)
    changes."""
    global _switch
    if _switch is None:
        _switch = _Switch()
    return _switch


def is_offline():
    return QgsSettings().value(KEY_OFFLINE, False, type=bool)


def set_offline(offline):
    if bool(offline) == is_offline():
        return
    QgsSettings().setValue(KEY_OFFLINE, bool(offline))
    switch().changed.emit(bool(offline))


def starts_offline():
    """True (the default): each QGIS session starts offline; the user connects with
    the switch. False: the switch is as the last session left it."""
    return QgsSettings().value(KEY_OFFLINE_AT_START, True, type=bool)


def set_starts_offline(offline):
    QgsSettings().setValue(KEY_OFFLINE_AT_START, bool(offline))


def kept_parts():
    stored = QgsSettings().value(KEY_OFFLINE_KEEP, "", type=str) or ""
    return [part for part in str(stored).split(",") if part in PARTS]


def set_kept_parts(parts):
    parts = [part for part in PARTS if part in parts]
    if parts == kept_parts():
        return
    QgsSettings().setValue(KEY_OFFLINE_KEEP, ",".join(parts))
    if is_offline():
        switch().changed.emit(True)


def active(part):
    """May the plugin reach this part now?"""
    return not is_offline() or part in kept_parts()


def server_part(kind):
    """The part of a server of this kind (Home Assistant: "home")."""
    return "home" if kind == "ha" else "servers"
