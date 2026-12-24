"""With QGIS installed: a replay changes the map, and stopping it undoes it all."""

import sys
from pathlib import Path

import pytest

pytest.importorskip("qgis.core")
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qgis.core import (  # noqa: E402
    Qgis, QgsFeature, QgsFeatureRequest, QgsProject, QgsTemporalNavigationObject,
    QgsVectorLayer, QgsVectorLayerTemporalContext)
from qgis.PyQt.QtCore import QDateTime, Qt  # noqa: E402
from qgis.testing import start_app  # noqa: E402

start_app()

from homeQGIS.toolbelt import layer_tree, replay as module  # noqa: E402


@pytest.fixture
def session(monkeypatch):
    QgsProject.instance().clear()
    navigation = QgsTemporalNavigationObject()
    monkeypatch.setattr(module.Replay, "_navigation", staticmethod(lambda: (navigation, None)))
    session = module.Replay()
    session.navigation = navigation
    yield session
    session.stop()
    QgsProject.instance().clear()


def points(name):
    layer = QgsVectorLayer("Point?field=time:datetime", name, "memory")
    assert layer.isValid()
    return layer


def test_stop_puts_the_map_back(session):
    project, root = QgsProject.instance(), QgsProject.instance().layerTreeRoot()
    mine, lines, new = points("mine"), points("lines"), points("new")
    day = layer_tree.section("history", project).addGroup("day")
    day.setItemVisibilityChecked(False)
    for layer in (mine, lines):
        project.addMapLayer(layer, False)
        day.addLayer(layer)
    root.findLayer(mine.id()).setItemVisibilityChecked(False)
    other = layer_tree.section("home", project).addGroup("replay")
    project.addMapLayer(new, False)
    other.addLayer(new)
    new_id = new.id()

    session.begin()
    session.added([new])
    session.follow(mine, "time")
    session.follow(new, "time", trail_s=60)
    session.show(mine, True)
    session.show(lines, False)
    session.play(1_700_000_000, 1_700_003_600)
    assert session.is_active() and root.findLayer(mine.id()).isVisible()
    assert mine.temporalProperties().isActive()
    assert session.navigation.navigationMode() == Qgis.TemporalNavigationMode.Animated
    assert 290 <= session.navigation.totalFrameCount() <= 310

    session.stop()
    assert not session.is_active()
    assert not mine.temporalProperties().isActive()
    assert not root.findLayer(mine.id()).itemVisibilityChecked()
    assert root.findLayer(lines.id()).itemVisibilityChecked()
    assert not day.itemVisibilityChecked()
    assert session.navigation.navigationMode() != Qgis.TemporalNavigationMode.Animated
    assert project.mapLayer(new_id) is None
    assert layer_tree.find_section("home", project) is None   # emptied: removed


def seen(session, layer, frame):
    """How many features QGIS draws at this frame (the filter of its renderer)."""
    context = QgsVectorLayerTemporalContext()
    context.setLayer(layer)
    text = layer.temporalProperties().createFilterString(
        context, session.navigation.dateTimeRangeForFrameNumber(frame))
    return len(list(layer.getFeatures(QgsFeatureRequest().setFilterExpression(text))))


@pytest.mark.parametrize("spec", (Qt.TimeSpec.UTC, Qt.TimeSpec.LocalTime))
def test_features_appear_with_time(session, spec):
    """In UTC, as a GeoPackage gives them, or in local time."""
    layer, start = points("day"), 1_700_000_000
    features = []
    for i in range(300):   # one per frame of 12 s
        feature = QgsFeature(layer.fields())
        feature["time"] = QDateTime.fromMSecsSinceEpoch((start + i * 12) * 1000).toTimeSpec(spec)
        features.append(feature)
    layer.dataProvider().addFeatures(features)
    QgsProject.instance().addMapLayer(layer)
    session.begin()
    session.play(start, start + 3600)
    session.follow(layer, "time")
    assert [seen(session, layer, frame) for frame in (0, 99, 299)] == [1, 100, 300]
    session.follow(layer, "time", trail_s=120)
    assert seen(session, layer, 99) in (10, 11)
    session.follow(layer, "time", only="false")
    assert seen(session, layer, 299) == 0


def test_layers_asked_for_stay(session):
    project, layer = QgsProject.instance(), points("day")
    project.addMapLayer(layer)
    session.begin()
    session.added([layer])
    session.keep([layer])
    session.stop()
    assert project.mapLayer(layer.id()) is not None


def test_closing_the_project_ends_it(session):
    layer = points("day")
    QgsProject.instance().addMapLayer(layer)
    session.begin()
    session.show(layer, False)
    session.play(1_700_000_000, 1_700_003_600)
    QgsProject.instance().clear()
    assert not session.is_active()
    assert session.navigation.animationState() == Qgis.AnimationState.Idle


def test_a_frame_never_covers_less_than_a_reading():
    assert module.frame_step(0, 60) == 2
    assert module.frame_step(0, 3600) == 12
