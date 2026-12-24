"""With QGIS installed: a replay changes the map, and stopping it undoes it all."""

import sys
from pathlib import Path

import pytest

pytest.importorskip("qgis.core")
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qgis.core import (  # noqa: E402
    Qgis, QgsFeatureRequest, QgsProject, QgsTemporalNavigationObject,
    QgsVectorLayer, QgsVectorLayerTemporalContext)
from qgis.gui import QgsTemporalControllerWidget  # noqa: E402
from qgis.testing import start_app  # noqa: E402

start_app()

from homeQGIS.history import track  # noqa: E402
from homeQGIS.toolbelt import layer_tree, replay as module  # noqa: E402


@pytest.fixture
def session(monkeypatch):
    QgsProject.instance().clear()
    session = module.Replay()
    session.navigation = QgsTemporalNavigationObject()
    monkeypatch.setattr(module.Replay, "_navigation", staticmethod(lambda: (session.navigation, None)))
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
    session.show(mine, True)
    session.show(lines, False)
    session.play(1_700_000_000, 1_700_003_600)
    assert session.is_active() and root.findLayer(mine.id()).isVisible()
    assert session.navigation.navigationMode() == Qgis.TemporalNavigationMode.Animated
    assert 290 <= session.navigation.totalFrameCount() <= 310

    session.stop()
    assert not session.is_active()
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


def test_the_robot_goes_from_reading_to_reading(session):
    """One robot per frame, its path growing behind it, whatever QGIS's panel does."""
    readings = [track.Reading(1_700_000_000 + 2 * i, 10 * i, 0, "cleaning", "o")
                for i in range(100)]
    frames = track.frames_by_reading(readings)
    robot, path = track.robot_layer(readings, frames), track.path_layer(readings)
    panel = QgsTemporalControllerWidget()   # the real one, on its own controller
    session.navigation = panel.temporalController()
    session.begin()
    session.added([robot, path])
    QgsProject.instance().addMapLayers([robot, path])
    session.play(frames[0].begin, frames[-1].end, [frame[:2] for frame in frames])
    assert session.navigation.totalFrameCount() == 100
    for frame in (0, 1, 50, 99):
        assert (seen(session, robot, frame), seen(session, path, frame)) == (1, frame)
    QgsProject.instance().addMapLayer(points("another"))   # the panel resets the frames
    assert session.navigation.totalFrameCount() == 100
    before = track.path_layer(readings, trail_s=20)
    assert seen(session, before, 50) in (10, 11)
    session.stop()
    assert session.navigation.frameDuration().originalUnit() != Qgis.TemporalUnit.IrregularStep


@pytest.mark.parametrize("panel", (True, False))
def test_regular_frames_and_layers_agree(session, panel):
    """The home replay, with QGIS's panel (which works in UTC) and without."""
    start = 1_700_000_000
    readings = [track.Reading(start + 2 * i, 10 * i, 0, "cleaning", "o") for i in range(600)]
    widget = QgsTemporalControllerWidget()
    if panel:
        session.navigation = widget.temporalController()
    session.begin()
    session.play(start + 0.4, start + 86400)
    robot = track.robot_layer(readings, track.frames_by_time(readings, start + 0.4, 288))
    assert [seen(session, robot, frame) for frame in range(7)] == [1, 1, 1, 1, 1, 0, 0]
    session.stop()   # before its panel goes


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
