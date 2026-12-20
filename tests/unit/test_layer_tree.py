"""The HomeQGIS group of the layer tree (toolbelt/layer_tree.py), on a small stand-in
of QGIS's layer tree: sections in their order, and projects of earlier versions
tidied up without touching the user's own layers."""

import pytest

from homeQGIS.toolbelt import layer_tree as lt


# -- a stand-in layer tree (what layer_tree.py uses of QGIS's) ----------------------

class Layer:
    count = 0

    def __init__(self, name, role="", raster=False, source="", valid=True):
        Layer.count += 1
        self._name, self._props, self._id = name, {}, f"{name}_{Layer.count}"
        self.raster, self._source, self._valid = raster, source or name, valid
        if role:
            self._props["domotiqgis/role"] = role

    def name(self):
        return self._name

    def id(self):
        return self._id

    def customProperty(self, key, default=None):
        return self._props.get(key, default)

    def setCustomProperty(self, key, value):
        self._props[key] = value

    def source(self):
        return self._source

    def isValid(self):
        return self._valid


class Raster(Layer):
    pass


class Node:
    def __init__(self):
        self._parent, self._children, self._props = None, [], {}
        self.checked = True

    def setItemVisibilityChecked(self, checked):
        self.checked = checked

    def parent(self):
        return self._parent

    def children(self):
        return list(self._children)

    def customProperty(self, key, default=None):
        return self._props.get(key, default)

    def setCustomProperty(self, key, value):
        self._props[key] = value

    def insertChildNode(self, index, node):
        node._parent = self
        self._children.insert(index, node)

    def removeChildNode(self, node):
        self._children.remove(node)
        node._parent = None

    def findLayers(self):
        found = []
        for child in self._children:
            found += [child] if isinstance(child, LayerNode) else child.findLayers()
        return found


class Group(Node):
    def __init__(self, name):
        super().__init__()
        self._name = name

    def name(self):
        return self._name

    def insertGroup(self, index, name):
        group = Group(name)
        self.insertChildNode(index, group)
        return group

    def addGroup(self, name):
        return self.insertGroup(len(self._children), name)

    def insertLayer(self, index, layer):
        node = LayerNode(layer)
        self.insertChildNode(index, node)
        return node

    def clone(self):
        copy = Group(self._name)
        copy._props = dict(self._props)
        for child in self._children:
            copy.insertChildNode(len(copy._children), child.clone())
        return copy


class LayerNode(Node):
    def __init__(self, layer):
        super().__init__()
        self._layer = layer

    def layer(self):
        return self._layer

    def clone(self):
        return LayerNode(self._layer)


class Project:
    def __init__(self):
        self.root = Group("")
        self.removed = []

    def layerTreeRoot(self):
        return self.root

    def addMapLayer(self, layer, add_to_tree=True):
        pass

    def removeMapLayers(self, ids):
        self.removed += ids
        for node in self.root.findLayers():
            if node.layer().id() in ids:
                node.parent().removeChildNode(node)


@pytest.fixture(autouse=True)
def stand_ins(monkeypatch):
    monkeypatch.setattr(lt, "QgsLayerTreeGroup", Group)
    monkeypatch.setattr(lt, "QgsLayerTreeLayer", LayerNode)
    monkeypatch.setattr(lt, "QgsRasterLayer", Raster)


def section_keys(project):
    return [g.customProperty(lt.SECTION_KEY) for g in lt.find_root(project).children()]


def where(project, layer_name):
    """The keys or names of the groups above a layer, from the top."""
    node = next(n for n in project.root.findLayers() if n.layer().name() == layer_name)
    path = []
    node = node.parent()
    while node is not None and node is not project.root:
        path.insert(0, node.customProperty(lt.SECTION_KEY) or node.name())
        node = node.parent()
    return path


# -- tests ----------------------------------------------------------------------------

def test_roles_go_to_their_section():
    assert lt.section_of_role("map/rooms") == "robot"
    assert lt.section_of_role("restrictions/zones") == "robot"
    assert lt.section_of_role("map/sensors") == "home"
    assert lt.section_of_role("map/obstacle_diary") == "history"
    assert lt.section_of_role("insights/dust_age") == "history"
    assert lt.section_of_role("views/camera") == "history"
    assert lt.section_of_role("wifi/map") == "wifi"
    assert lt.section_of_role("") is None
    assert lt.section_of_role("something/else") is None


def test_sections_in_their_order_whatever_the_order_of_creation():
    project = Project()
    for key in ("robot", "wifi", "home", "history"):
        lt.section(key, project)
    assert section_keys(project) == ["home", "wifi", "history", "robot"]
    assert lt.section("wifi", project) is lt.section("wifi", project)   # found again


def test_tidy_an_earlier_project():
    project = Project()
    root = project.root
    mine = Layer("my roads")
    root.insertLayer(0, mine)                                    # the user's own
    root.insertLayer(0, Layer("survey", "wifi/points"))
    root.insertLayer(0, Raster("Wi-Fi signal (dBm)", source="a.tif"))   # untagged
    root.insertLayer(0, Raster("Wi-Fi signal (dBm)", source="a.tif"))   # its copy
    old = root.insertGroup(len(root.children()), "Valetudo")
    old.insertLayer(0, Layer("rooms", "map/rooms"))
    old.insertLayer(0, Layer("robot", "map/robot"))
    old.insertLayer(0, Layer("sensors", "map/sensors"))
    history = root.insertGroup(0, "Robot history")
    history.setCustomProperty(lt.HISTORY_KEY, "root")
    week = history.addGroup("Week 50")
    week.setCustomProperty(lt.HISTORY_KEY, "2026-W50")
    week.insertLayer(0, Layer("outings 12/12"))   # history layers have no role
    pi = root.insertGroup(0, "Cartes Wi-Fi (Pi)")
    pi.insertLayer(0, Layer("Wi-Fi 12/12"))

    lt.tidy(project)

    assert where(project, "my roads") == []                      # not moved
    assert where(project, "rooms") == [lt.ROOT, "robot"]
    assert where(project, "robot") == [lt.ROOT, "robot"]
    assert where(project, "sensors") == [lt.ROOT, "home"]
    assert where(project, "survey") == [lt.ROOT, "wifi"]
    assert where(project, "Wi-Fi signal (dBm)") == [lt.ROOT, "wifi"]
    assert where(project, "outings 12/12") == [lt.ROOT, "history", "Week 50"]
    assert where(project, "Wi-Fi 12/12") == [lt.ROOT, "wifi", "Cartes Wi-Fi (Pi)"]
    assert len(project.removed) == 1                             # the copy of a.tif
    # The old groups are gone, and the robot's layers kept their order
    names = [child.name() for child in root.children() if isinstance(child, Group)]
    assert "Valetudo" not in names and "Robot history" not in names
    robot = lt.find_section("robot", project)
    assert [n.layer().name() for n in robot.children()] == ["robot", "rooms"]
    # A second pass changes nothing
    assert lt.tidy(project) == 0


def test_old_group_with_a_user_layer_stays():
    project = Project()
    old = project.root.insertGroup(0, "Valetudo")
    old.insertLayer(0, Layer("rooms", "map/rooms"))
    old.insertLayer(0, Layer("my notes"))
    lt.tidy(project)
    assert where(project, "my notes") == ["Valetudo"]
    assert where(project, "rooms") == [lt.ROOT, "robot"]


def test_nothing_of_ours_creates_nothing():
    project = Project()
    project.root.insertLayer(0, Layer("my roads"))
    assert lt.tidy(project) == 0
    assert lt.find_root(project) is None


def test_prune_removes_empty_groups():
    project = Project()
    lt.section("robot", project)
    wifi = lt.section("wifi", project)
    wifi.insertLayer(0, Layer("survey", "wifi/points"))
    lt.prune(project)
    assert section_keys(project) == ["wifi"]
    wifi.removeChildNode(wifi.children()[0])
    lt.prune(project)
    assert lt.find_root(project) is None
