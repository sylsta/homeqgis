"""Where HomeQGIS puts its layers in the project's layer tree.

Every layer of the plugin goes in one "HomeQGIS" group, in a sub-group per
part of the plugin, from top to bottom:

    HomeQGIS
        Home       Home Assistant: the sensors placed on the map, the home replay
        Wi-Fi      the Wi-Fi survey, the networks seen, the Wi-Fi maps (QGIS, Pi)
        History    the robot's outings (a group per week), what they tell
                   (days since cleaned, trouble spots), obstacle diary, camera views
        Robot      the robot's map: robot, path, obstacles, zones, rooms; the
                   editable no-go zones and walls; map changes, wall lines, snapshots

The order matters for drawing: the robot's rooms are filled, so the Robot group
is at the bottom and what is drawn over the floor comes above it.

The groups are found again by a hidden custom property (SECTION_KEY), not by
their name: they keep working if the user renames them, and in any language.
They are created only when a layer goes in them.

tidy() moves the layers and groups of earlier versions (a "Valetudo" group, a
"Robot history" group, Wi-Fi layers at the top of the tree…) into this
structure when a project is opened. It only moves what the plugin made; a layer
of the user's own is never moved or removed.

Layers are moved as the PyQGIS cookbook does it: the node is cloned, the clone
inserted where it goes, then the original node removed (the layer stays in the
project, since the clone still points to it).
"""

from qgis.core import QgsLayerTreeGroup, QgsLayerTreeLayer, QgsProject, QgsRasterLayer

from .i18n import tr
from .project_layers import role_of, tag

SECTION_KEY = "homeqgis/section"   # custom property of our groups: "root" or a section
ROOT = "root"
SECTIONS = ("home", "wifi", "history", "robot")   # their order, from top to bottom

# Custom properties of the groups made by other parts of the plugin
HISTORY_KEY = "domotiqgis/history"           # history/tab.py: "root", a week, a day
REPLAY_KEY = "domotiqgis/home_replay"        # home/detail.py: the home replay
PI_MAPS_KEY = "homeqgis/pi_maps"             # wifi/pi_maps.py: the Pi's Wi-Fi maps

WIFI_MAP_ROLE = "wifi/map"                   # the Wi-Fi map built in QGIS (a raster)
LEGACY_GROUP = "Valetudo"                    # the group of earlier versions
# Names of groups and untagged layers of earlier versions, in every language the
# plugin has had (they were not tagged then)
LEGACY_PI_GROUPS = {"Wi-Fi maps (Pi)", "Cartes Wi-Fi (Pi)"}
LEGACY_WIFI_MAPS = {"Wi-Fi signal (dBm)", "Signal Wi-Fi (dBm)"}


def names():
    """The groups' names, in the language of QGIS (the user may rename them)."""
    return {ROOT: "HomeQGIS", "home": tr("Home"), "wifi": tr("Wi-Fi"),
            "history": tr("History"), "robot": tr("Robot")}


def section_of_role(role):
    """The section a layer of ours goes in, from its role tag (project_layers.tag),
    or None for a layer that is not ours."""
    if not role:
        return None
    if role == "map/sensors":
        return "home"
    if role.startswith("wifi/"):
        return "wifi"
    if role in ("map/obstacle_diary", "views/camera") or role.startswith("insights/"):
        return "history"
    if role.startswith(("map/", "restrictions/")):
        return "robot"
    return None


# -- the groups -------------------------------------------------------------------------

def _child_groups(group):
    return [child for child in group.children() if isinstance(child, QgsLayerTreeGroup)]


def find_root(project=None):
    """The "HomeQGIS" group, or None (searched at the top of the tree only)."""
    tree = (project or QgsProject.instance()).layerTreeRoot()
    return next((g for g in _child_groups(tree) if g.customProperty(SECTION_KEY) == ROOT),
                None)


def root_group(project=None):
    """The "HomeQGIS" group, created at the top of the tree if needed."""
    found = find_root(project)
    if found is None:
        found = (project or QgsProject.instance()).layerTreeRoot().insertGroup(0, names()[ROOT])
        found.setCustomProperty(SECTION_KEY, ROOT)
    return found


def find_section(key, project=None):
    """A section's group, or None if it does not exist (nothing created)."""
    top = find_root(project)
    if top is None:
        return None
    return next((g for g in _child_groups(top) if g.customProperty(SECTION_KEY) == key), None)


def section(key, project=None):
    """A section's group ("home", "wifi", "history" or "robot"), created in its
    place (SECTIONS order) if needed, with the "HomeQGIS" group."""
    found = find_section(key, project)
    if found is not None:
        return found
    top = root_group(project)
    # Before the first existing section that comes after it in SECTIONS
    later = SECTIONS[SECTIONS.index(key) + 1:]
    index = len(top.children())
    for i, child in enumerate(top.children()):
        if child.customProperty(SECTION_KEY) in later:
            index = i
            break
    found = top.insertGroup(index, names()[key])
    found.setCustomProperty(SECTION_KEY, key)
    return found


def section_for_layer(layer, project=None):
    """The group a layer of ours goes in (by its role), or the HomeQGIS group."""
    key = section_of_role(role_of(layer))
    return section(key, project) if key else root_group(project)


def is_inside(node, group):
    """Whether node is group itself or somewhere below it."""
    while node is not None:
        if node is group:
            return True
        node = node.parent()
    return False


def move(node, target, index=None):
    """Move a layer or group node to target (at index, else at the end)."""
    parent = node.parent()
    clone = node.clone()
    target.insertChildNode(len(target.children()) if index is None else index, clone)
    if parent is not None:
        parent.removeChildNode(node)
    return clone


def prune(project=None):
    """Remove our groups left empty (sections, then the HomeQGIS group)."""
    top = find_root(project)
    if top is None:
        return
    for group in _child_groups(top):
        if group.customProperty(SECTION_KEY) in SECTIONS and not group.children():
            top.removeChildNode(group)
    if not top.children():
        top.parent().removeChildNode(top)


# -- projects of earlier versions ---------------------------------------------------

def tidy(project=None):
    """Put the plugin's layers and groups where they go (see the module's docstring).
    Returns how many nodes were moved or removed."""
    project = project or QgsProject.instance()
    tree = project.layerTreeRoot()
    changed = _tag_legacy_wifi_maps(project)

    # Our layers, by their role: in tree order, so that their order is kept
    for node in tree.findLayers():
        layer = node.layer()
        key = section_of_role(role_of(layer)) if layer is not None else None
        if key is None:
            continue
        # Already in its section (or in a group of ours inside it): left there
        current = find_section(key, project)
        if current is not None and is_inside(node, current):
            continue
        move(node, section(key, project))
        changed += 1

    # Groups made by the plugin outside the HomeQGIS group
    top = find_root(project)
    for group in _child_groups(tree):
        if group is top:
            continue
        if group.customProperty(HISTORY_KEY) == "root":   # "Robot history": its weeks
            target = section("history", project)
            for child in list(group.children()):
                move(child, target)
            tree.removeChildNode(group)
            changed += 1
        elif group.customProperty(REPLAY_KEY):
            move(group, section("home", project))
            changed += 1
        elif group.customProperty(PI_MAPS_KEY) or group.name() in LEGACY_PI_GROUPS:
            group.setCustomProperty(PI_MAPS_KEY, True)
            move(group, section("wifi", project))
            changed += 1
        elif group.name() == LEGACY_GROUP and not group.children():
            tree.removeChildNode(group)   # emptied above; one with the user's layers stays
            changed += 1
    return changed


def _tag_legacy_wifi_maps(project):
    """Wi-Fi maps built by earlier versions had no role: tag them; drop the copies of
    one file (each build added a layer, on the same file once the project was saved)
    and those whose file is gone (a temporary file of an earlier session).
    Returns how many layers were removed."""
    seen, removed = set(), []
    for node in project.layerTreeRoot().findLayers():
        layer = node.layer()
        if not isinstance(layer, QgsRasterLayer):
            continue
        if not role_of(layer):
            if layer.name() not in LEGACY_WIFI_MAPS:
                continue
            tag(layer, WIFI_MAP_ROLE)
        elif role_of(layer) != WIFI_MAP_ROLE:
            continue
        source = layer.source()
        if source in seen or not layer.isValid():
            removed.append(layer.id())
        else:
            seen.add(source)
    if removed:
        project.removeMapLayers(removed)
    return len(removed)


def add_layer(project, layer, key=None, index=0):
    """Add a layer to the project, in its section (key, else from its role), at
    index. Returns its tree node."""
    project.addMapLayer(layer, False)
    group = section(key, project) if key else section_for_layer(layer, project)
    return group.insertLayer(index, layer)


def layer_nodes(group):
    """The layer nodes directly in a group."""
    return [child for child in group.children() if isinstance(child, QgsLayerTreeLayer)]
