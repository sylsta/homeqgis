"""Ready-made views of the map: one click shows the layers of one use and hides the
others, among the plugin's layers (the HomeQGIS group: toolbelt/layer_tree.py).

    Live       the robot now: robot, path, obstacles, zones, rooms; the sensors
    Cleaning   what to clean: rooms, zones, the editable no-go zones and walls, the
               robot and its dock, map changes and wall lines, days since cleaned
               and trouble spots
    History    the rooms under the robot's outings, the obstacle diary, the camera views
    Wi-Fi      the rooms under the Wi-Fi survey and maps
    Home       the rooms under Home Assistant's sensors and the home replay

Each view decides, for each group of the HomeQGIS group, whether it is shown,
and, where it says which roles, which of its layers (the other layers and the
groups in it are hidden). A group it shows whole ("all") shows again what a view
hid in it, but keeps the choices made by the plugin's tabs inside its sub-groups
(e.g. a day's points layer, hidden by the History tab). The user's own layers,
outside the HomeQGIS group, are left as they are.

The view is then recorded as a QGIS map theme ("HomeQGIS · Live"…) with
QgsMapThemeCollection.createThemeFromCurrentState(): it can be chosen again from
the Layers panel's map themes button, or for a map in a print layout. Choosing
the view again records it again, with the layers added since (a new day of
history, a new Wi-Fi map): changes made to these themes in QGIS are replaced.
createThemeFromCurrentState() reads the legend from the layer tree model, which
must be given (QGIS's source calls it without checking): the Layers panel's.
"""

import fnmatch

from qgis.core import QgsLayerTreeLayer, QgsMapThemeCollection, QgsProject

from ..toolbelt import layer_tree
from ..toolbelt.i18n import tr
from ..toolbelt.project_layers import role_of

ALL = "all"
ROOMS = ("map/rooms",)
VIEWS = {   # view -> {section: ALL or role patterns}; a section not named is hidden
    "live": {"robot": ("map/rooms", "map/areas", "map/lines", "map/robot", "map/obstacles"),
             "home": ("map/sensors",)},
    "cleaning": {"robot": ("map/rooms", "map/areas", "map/robot", "restrictions/*",
                           "map/changes", "map/wall_lines"),
                 "history": ("insights/*",)},
    "history": {"robot": ROOMS, "history": ALL},
    "wifi": {"robot": ROOMS, "wifi": ALL},
    "home": {"robot": ROOMS, "home": ALL},
}


def labels():
    return {"live": tr("Live"), "cleaning": tr("Cleaning"), "history": tr("History"),
            "wifi": tr("Wi-Fi"), "home": tr("Home")}


def theme_name(key):
    return f"HomeQGIS · {labels()[key]}"


def _shown(role, patterns):
    return any(fnmatch.fnmatchcase(role, pattern) for pattern in patterns)


def _show_all(group):
    """Show what a view may have hidden in a group: its layers of ours (tagged) and
    its sub-groups, down the tree; untagged layers in sub-groups keep their state."""
    for child in group.children():
        if isinstance(child, QgsLayerTreeLayer):
            if child.layer() is not None and role_of(child.layer()):
                child.setItemVisibilityChecked(True)
        else:
            child.setItemVisibilityChecked(True)
            _show_all(child)


def apply(key, model, project=None):
    """Show the view's layers, hide the others of the HomeQGIS group, and record the
    view as a map theme. model: the Layers panel's QgsLayerTreeModel.
    Returns False when the project has no HomeQGIS group yet."""
    project = project or QgsProject.instance()
    top = layer_tree.find_root(project)
    if top is None:
        return False
    rules = VIEWS[key]
    for group in top.children():
        rule = rules.get(group.customProperty(layer_tree.SECTION_KEY))
        group.setItemVisibilityChecked(rule is not None)
        if rule is None:
            continue   # hidden whole, as it was set inside
        if rule == ALL:
            _show_all(group)
            continue
        for child in group.children():
            if isinstance(child, QgsLayerTreeLayer):
                layer = child.layer()
                child.setItemVisibilityChecked(
                    layer is not None and _shown(role_of(layer), rule))
            else:   # a group of ours in it (weeks, home replay, Pi maps): not this view
                child.setItemVisibilityChecked(False)
    top.setItemVisibilityChecked(True)
    if model is not None:
        record = QgsMapThemeCollection.createThemeFromCurrentState(project.layerTreeRoot(),
                                                                   model)
        themes = project.mapThemeCollection()
        name = theme_name(key)
        if themes.hasMapTheme(name):
            themes.update(name, record)
        else:
            themes.insert(name, record)
    return True
