"""Ready-made views of the map (map/views.py), on the stand-in layer tree of
test_layer_tree.py."""

import pytest

from homeQGIS.map import views
from homeQGIS.toolbelt import layer_tree as lt

from .test_layer_tree import Group, Layer, LayerNode, Project, Raster


@pytest.fixture(autouse=True)
def stand_ins(monkeypatch):
    monkeypatch.setattr(lt, "QgsLayerTreeGroup", Group)
    monkeypatch.setattr(lt, "QgsLayerTreeLayer", LayerNode)
    monkeypatch.setattr(lt, "QgsRasterLayer", Raster)
    monkeypatch.setattr(views, "QgsLayerTreeLayer", LayerNode)


def build():
    project = Project()
    mine = project.root.insertLayer(0, Layer("my roads"))
    robot = lt.section("robot", project)
    nodes = {name: robot.insertLayer(0, Layer(name, f"map/{name}"))
             for name in ("rooms", "areas", "lines", "robot", "obstacles", "changes")}
    nodes["zones_edit"] = robot.insertLayer(0, Layer("zones", "restrictions/zones"))
    history = lt.section("history", project)
    nodes["dust"] = history.insertLayer(0, Layer("dust", "insights/dust_age"))
    week = history.addGroup("Week 50")
    points = week.insertLayer(0, Layer("points 12/12"))
    points.setItemVisibilityChecked(False)   # hidden by the history tab
    nodes["points"] = points
    wifi = lt.section("wifi", project)
    nodes["survey"] = wifi.insertLayer(0, Layer("survey", "wifi/points"))
    home = lt.section("home", project)
    nodes["sensors"] = home.insertLayer(0, Layer("sensors", "map/sensors"))
    return project, nodes, mine, week


def sections(project):
    return {g.customProperty(lt.SECTION_KEY): g.checked for g in lt.find_root(project).children()}


def test_live():
    project, nodes, mine, week = build()
    mine.setItemVisibilityChecked(False)
    assert views.apply("live", None, project)
    assert sections(project) == {"home": True, "wifi": False, "history": False, "robot": True}
    assert nodes["robot"].checked and nodes["lines"].checked and nodes["rooms"].checked
    assert not nodes["changes"].checked and not nodes["zones_edit"].checked
    assert nodes["sensors"].checked
    assert not mine.checked   # the user's layer left as it was


def test_cleaning_shows_insights_not_the_weeks():
    project, nodes, _mine, week = build()
    views.apply("cleaning", None, project)
    assert sections(project)["history"] is True
    assert nodes["dust"].checked and not week.checked
    assert nodes["zones_edit"].checked and nodes["changes"].checked
    assert not nodes["lines"].checked


def test_history_keeps_choices_inside():
    project, nodes, _mine, week = build()
    views.apply("cleaning", None, project)   # hides the week group
    views.apply("history", None, project)
    assert sections(project) == {"home": False, "wifi": False, "history": True, "robot": True}
    assert nodes["rooms"].checked and not nodes["robot"].checked
    assert week.checked and nodes["dust"].checked   # shown again
    assert not nodes["points"].checked   # its own choice, kept
    # Only the rooms of the robot's group
    assert [n.layer().name() for n in lt.find_section("robot", project).children()
            if n.checked] == ["rooms"]


def test_no_group_no_view():
    assert views.apply("live", None, Project()) is False
