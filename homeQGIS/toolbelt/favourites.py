"""Favourite cleanings: named sets of rooms, number of passes and presets (fan speed,
water usage, operation mode), run in one click from the Clean tab or QGIS's search bar.

They are kept in the QGIS settings (KEY_FAVOURITES, a JSON list), each with the id of
the robot it was made for: a robot only shows its own. A favourite keeps both the ids
and the names of its rooms, so that it still finds them after the robot renumbered its
rooms (a new map): by id first, else by name.

No Qt widget here (the Clean tab shows them: panel/clean_tab.py).
"""

import json

from qgis.core import QgsSettings

KEY_FAVOURITES = "valetudo/favourite_cleanings"


def _all():
    try:
        stored = json.loads(QgsSettings().value(KEY_FAVOURITES, "[]", type=str) or "[]")
    except (TypeError, ValueError):
        return []
    return [f for f in stored if isinstance(f, dict) and f.get("name")]


def _save_all(favourites):
    QgsSettings().setValue(KEY_FAVOURITES, json.dumps(favourites, ensure_ascii=False))


def load(robot_id):
    """The favourites of this robot, in their order."""
    return [f for f in _all() if f.get("robot", "") == (robot_id or "")]


def save(robot_id, favourite, replace_name=None):
    """Add a favourite (or replace the one named replace_name) for this robot."""
    favourite = dict(favourite, robot=robot_id or "")
    favourites = _all()
    for index, existing in enumerate(favourites):
        if existing.get("robot", "") == favourite["robot"] \
                and existing.get("name") == (replace_name or favourite["name"]):
            favourites[index] = favourite
            break
    else:
        favourites.append(favourite)
    _save_all(favourites)


def remove(robot_id, name):
    _save_all([f for f in _all()
               if not (f.get("robot", "") == (robot_id or "") and f.get("name") == name)])


def rename(robot_id, old, new):
    favourites = _all()
    for favourite in favourites:
        if favourite.get("robot", "") == (robot_id or "") and favourite.get("name") == old:
            favourite["name"] = new
    _save_all(favourites)


def make(name, rooms, passes, presets):
    """A favourite: rooms [(id, name)], passes (int), presets {capability: preset}."""
    return {"name": name, "rooms": [[str(i), n] for i, n in rooms],
            "passes": int(passes or 1), "presets": dict(presets or {})}


def resolve_rooms(favourite, segments):
    """The ids of the favourite's rooms on the robot now ([(id, name)] segments): by id,
    else by name (case ignored). Rooms found neither way are left out."""
    by_id = {str(i): n for i, n in segments}
    by_name = {str(n).strip().casefold(): str(i) for i, n in segments}
    ids = []
    for room_id, room_name in favourite.get("rooms", []):
        if str(room_id) in by_id:
            ids.append(str(room_id))
        elif str(room_name).strip().casefold() in by_name:
            ids.append(by_name[str(room_name).strip().casefold()])
    return list(dict.fromkeys(ids))   # (once each, in order)
