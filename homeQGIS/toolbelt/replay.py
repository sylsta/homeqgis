"""The replay in progress, and the map put back as it was when it is stopped.

A replay (an outing of the robot in history/tab.py, the home's sensors in
home/detail.py) changes the map: it hides layers, adds some, filters others by
time and drives QGIS's Temporal Controller. Each change goes through here, which
notes the state before it, so that stop() undoes them all:

    session = replay()
    session.begin()                     # stops the one in progress, if any
    session.show(layer, False)          # hide (or show) a layer
    session.follow(layer, "time")       # its features appear with time
    session.added([layer])              # layers to remove at the end
    session.play(start, end)

One replay at a time. Closing the project ends it: its layers go with it, and QGIS
resets its Temporal Controller itself.
"""

from qgis.PyQt.QtCore import QDateTime, QObject, pyqtSignal
from qgis.PyQt.QtWidgets import QAction
from qgis.core import Qgis, QgsDateTimeRange, QgsFeatureRequest, QgsInterval, QgsProject

from . import layer_tree

REPLAY_SECONDS = 30      # a replay lasts about this long…
REPLAY_FPS = 10
TRAIL_FRAMES = 10        # follow(trail=True): how long a point stays (about 1 s)


def frame_step(start, end, seconds=REPLAY_SECONDS):
    """The time (s) one frame covers, for [start, end] to play in about seconds."""
    return max(2, round((end - start) / (seconds * REPLAY_FPS)))


def local_offset(layer, field):
    """Seconds to add to this field's times to read them as local times.

    A GeoPackage gives its times in UTC, the Temporal Controller works in local time,
    and QGIS compares the two as written, whatever their time zones
    (qgsexpressionnodeimpl.cpp): without this, in Paris, a replay is one or two hours
    late and all the points show from its first frame."""
    for feature in layer.getFeatures(QgsFeatureRequest().setLimit(1)):
        t = feature[field]
        if isinstance(t, QDateTime) and t.isValid():
            return t.toLocalTime().offsetFromUtc() - t.offsetFromUtc()
    return 0


class Replay(QObject):
    changed = pyqtSignal()   # a replay starts or ends: the Stop buttons show or hide

    def __init__(self, parent=None):
        super().__init__(parent)
        self._active = False
        self._forget()

    def _forget(self):
        self._layers = {}        # layer id -> its box ticked before
        self._groups = []        # (group node, its box ticked before)
        self._temporal = {}      # layer id -> its temporal settings before
        self._added = set()      # ids of the layers to remove at the end
        self._controller = None  # the Temporal Controller before, see play()

    def is_active(self):
        return self._active

    # -- changing the map ----------------------------------------------------------------

    def begin(self):
        self.stop()
        self._active = True
        QgsProject.instance().cleared.connect(self._on_project_cleared)
        self.changed.emit()

    def show(self, layer, shown):
        """Tick (or untick) a layer; to be seen, its groups must be ticked too."""
        node = QgsProject.instance().layerTreeRoot().findLayer(layer.id())
        if node is None:
            return
        self._layers.setdefault(layer.id(), node.itemVisibilityChecked())
        node.setItemVisibilityChecked(shown)
        group = node.parent() if shown else None
        while group is not None and group.parent() is not None:   # (not the root)
            if not group.itemVisibilityChecked():
                self._groups.append((group, False))
                group.setItemVisibilityChecked(True)
            group = group.parent()

    def follow(self, layer, field, trail_s=0, only=""):
        """The layer's features appear at the time in this field, and stay; with
        trail_s, for that many seconds only. only: an expression, the others never
        appear."""
        properties = layer.temporalProperties()
        self._temporal.setdefault(layer.id(), (
            properties.isActive(), properties.mode(), properties.startExpression(),
            properties.endExpression()))
        # An expression rather than the field itself: see local_offset()
        start = f'"{field}" + make_interval(0, 0, 0, 0, 0, 0, {local_offset(layer, field)})'
        if only:
            start = f"CASE WHEN {only} THEN {start} END"   # else NULL: not shown
        properties.setMode(Qgis.VectorTemporalMode.FeatureDateTimeStartAndEndFromExpressions)
        properties.setStartExpression(start)
        properties.setEndExpression(
            f"({start}) + make_interval(0, 0, 0, 0, 0, 0, {trail_s})" if trail_s else "")
        properties.setIsActive(True)

    def added(self, layers):
        """Layers put on the map for this replay only."""
        self._added.update(layer.id() for layer in layers)

    def keep(self, layers):
        """The user asked for these layers meanwhile ("Load on map"): they stay."""
        self._added.difference_update(layer.id() for layer in layers)

    # -- the Temporal Controller -----------------------------------------------------------

    @staticmethod
    def _navigation():
        """(the controller, the action showing its panel), None when missing."""
        from qgis.utils import iface
        if iface is None:
            return None, None
        navigation = iface.mapCanvas().temporalController()
        if not hasattr(navigation, "setTemporalExtents"):
            navigation = None
        return navigation, iface.mainWindow().findChild(QAction, "mActionTemporalController")

    def play(self, start, end):
        """Play [start, end] (Unix times) in about REPLAY_SECONDS; the Temporal
        Controller's panel is opened if needed."""
        navigation, action = self._navigation()
        if navigation is None:
            return
        opened = action is not None and not action.isChecked()
        self._controller = (navigation.navigationMode(), navigation.temporalExtents(),
                            navigation.frameDuration(), navigation.framesPerSecond(), opened)
        if opened:
            action.trigger()
        step = frame_step(start, end)
        navigation.setNavigationMode(Qgis.TemporalNavigationMode.Animated)
        navigation.setTemporalExtents(QgsDateTimeRange(
            QDateTime.fromMSecsSinceEpoch(int(start * 1000)),
            QDateTime.fromMSecsSinceEpoch(int((end + step) * 1000))))
        navigation.setFrameDuration(QgsInterval(step))
        navigation.setFramesPerSecond(REPLAY_FPS)
        navigation.setCurrentFrameNumber(0)
        navigation.playForward()

    def _restore_controller(self):
        navigation, action = self._navigation()
        if self._controller is None or navigation is None:
            return
        mode, extents, duration, fps, opened = self._controller
        navigation.pause()
        navigation.setNavigationMode(mode)   # first: the map is no longer filtered
        navigation.setTemporalExtents(extents)
        navigation.setFrameDuration(duration)
        navigation.setFramesPerSecond(fps)
        if opened and action is not None and action.isChecked():
            action.trigger()   # it was closed

    # -- the end -----------------------------------------------------------------------------

    def _end(self):
        try:
            QgsProject.instance().cleared.disconnect(self._on_project_cleared)
        except (TypeError, RuntimeError):
            pass
        self._active = False
        self._forget()
        self.changed.emit()

    def _on_project_cleared(self):
        """The layers are gone, and QGIS has turned its controller off: only the
        playing itself is left to stop."""
        navigation, _action = self._navigation()
        if navigation is not None:
            navigation.pause()
        self._end()

    def stop(self, *_):
        """Stop the replay and put the map back as it was. Layers and groups removed
        meanwhile are skipped."""
        if not self._active:
            return
        self._restore_controller()
        project = QgsProject.instance()
        for layer_id, before in self._temporal.items():
            layer = project.mapLayer(layer_id)
            if layer is None:
                continue
            active, mode, start, end = before
            properties = layer.temporalProperties()
            properties.setMode(mode)
            properties.setStartExpression(start)
            properties.setEndExpression(end)
            properties.setIsActive(active)
            layer.triggerRepaint()
        root = project.layerTreeRoot()
        for layer_id, shown in self._layers.items():
            node = root.findLayer(layer_id)
            if node is not None:
                node.setItemVisibilityChecked(shown)
        for group, shown in self._groups:
            try:
                group.setItemVisibilityChecked(shown)
            except RuntimeError:   # removed meanwhile
                pass
        for layer_id in self._added:
            self._remove(root, layer_id)
        layer_tree.prune(project)
        self._end()

    @staticmethod
    def _remove(root, layer_id):
        """Remove a layer, and the groups inside the plugin's sections it leaves empty
        (the sections themselves: layer_tree.prune())."""
        node = root.findLayer(layer_id)
        group = node.parent() if node is not None else None
        QgsProject.instance().removeMapLayer(layer_id)
        while group is not None and group.parent() is not None and not group.children() \
                and not group.customProperty(layer_tree.SECTION_KEY):
            parent = group.parent()
            parent.removeChildNode(group)
            group = parent


_replay = None


def replay():
    """The one Replay of this QGIS session."""
    global _replay
    if _replay is None:
        _replay = Replay()
    return _replay
