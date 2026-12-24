"""The replay in progress, and the map put back as it was when it is stopped.

A replay (an outing of the robot in history/tab.py, the home's sensors in
home/detail.py) changes the map: it hides layers, adds some that follow the
time (history/track.py) and drives QGIS's Temporal Controller. Each change goes through here, which
notes the state before it, so that stop() undoes them all:

    session = replay()
    session.begin()                     # stops the one in progress, if any
    session.show(layer, False)          # hide (or show) a layer
    session.added([layer])              # layers to remove at the end
    session.play(start, end)

One replay at a time. Closing the project ends it: its layers go with it, and QGIS
resets its Temporal Controller itself.
"""

from qgis.PyQt.QtCore import QDateTime, QObject, pyqtSignal
from qgis.PyQt.QtWidgets import QAction
from qgis.core import Qgis, QgsDateTimeRange, QgsInterval, QgsProject

from . import layer_tree
from .project_layers import role_of

REPLAY_SECONDS = 30      # a replay lasts about this long…
REPLAY_FPS = 10
TRAIL_FRAMES = 10        # the home replay: how long the robot's path stays (about 1 s)


def frame_step(start, end, seconds=REPLAY_SECONDS):
    """The time (s) one frame covers, for [start, end] to play in about seconds."""
    return max(2, round((end - start) / (seconds * REPLAY_FPS)))


def clock(t):
    """A Unix time as the QDateTime to give to QGIS's temporal tools: what the clock on
    the wall says, marked as UTC.

    The Temporal Controller's panel works in UTC (its .ui file: it converts what it is
    given), and QGIS compares times as written, whatever their time zones
    (qgsexpressionnodeimpl.cpp). With this on both sides, the frames and the layers, they
    agree, and the panel shows the local time."""
    local = QDateTime.fromMSecsSinceEpoch(int(t) * 1000)
    return local.toUTC().addSecs(local.offsetFromUtc())


def unclock(moment):
    """The Unix time of a QDateTime made by clock()."""
    return QDateTime(moment.date(), moment.time()).toMSecsSinceEpoch() / 1000


def _range(start, end):
    return QgsDateTimeRange(clock(start), clock(end), True, False)


class Replay(QObject):
    changed = pyqtSignal()   # a replay starts or ends: the Stop buttons show or hide
    moved = pyqtSignal(float)   # the time (Unix) the map now shows

    def __init__(self, parent=None):
        super().__init__(parent)
        self._active = False
        self._forget()

    def _forget(self):
        self._layers = {}        # layer id -> its box ticked before
        self._groups = []        # (group node, its box ticked before)
        self._ranges = None      # the frames, when they are not regular
        self._added = set()      # ids of the layers to remove at the end
        self._controller = None  # the Temporal Controller before, see play()

    def is_active(self):
        return self._active

    # -- changing the map ----------------------------------------------------------------

    def begin(self):
        self.stop()
        self._active = True
        QgsProject.instance().cleared.connect(self._on_project_cleared)
        QgsProject.instance().layersAdded.connect(self._apply_ranges)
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

    def hide_present_robot(self):
        """The robot as it is now (with its dock) and its present path: not to be taken
        for those of the replay."""
        for layer in QgsProject.instance().mapLayers().values():
            if role_of(layer) in ("map/robot", "map/lines"):
                self.show(layer, False)

    def added(self, layers):
        """Layers put on the map for this replay only."""
        self._added.update(layer.id() for layer in layers)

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

    def play(self, start, end, frames=None):
        """Play [start, end] (Unix times) in the Temporal Controller, whose panel is opened
        if needed: in regular frames, in about REPLAY_SECONDS, or in these frames
        [(begin, end)…], at REPLAY_FPS."""
        navigation, action = self._navigation()
        if navigation is None:
            return
        opened = action is not None and not action.isChecked()
        self._controller = (navigation.navigationMode(), navigation.temporalExtents(),
                            navigation.frameDuration(), navigation.framesPerSecond(),
                            navigation.availableTemporalRanges(), opened)
        if opened:
            action.trigger()
        step = frame_step(start, end)
        navigation.setNavigationMode(Qgis.TemporalNavigationMode.Animated)
        navigation.setTemporalExtents(_range(start, end if frames else end + step))
        if frames:
            self._ranges = [_range(*frame) for frame in frames]
            navigation.setAvailableTemporalRanges(self._ranges)
            # ("source timestamps" in the panel). Set in two steps: QGIS ignores a
            # duration as long as the present one, whatever its unit.
            navigation.setFrameDuration(QgsInterval(2, Qgis.TemporalUnit.Hours))
            navigation.setFrameDuration(QgsInterval(1, Qgis.TemporalUnit.IrregularStep))
        else:
            navigation.setFrameDuration(QgsInterval(step))
        navigation.setFramesPerSecond(REPLAY_FPS)
        navigation.updateTemporalRange.connect(self._on_range)
        navigation.setCurrentFrameNumber(0)
        navigation.playForward()

    def _on_range(self, shown):
        """Another frame is shown, played or chosen with the slider: its last second."""
        if shown.end().isValid():   # (not when the controller is turned off)
            self.moved.emit(unclock(shown.end()) - 1)

    def _apply_ranges(self, *_):
        """A layer is added to the project: QGIS's panel has just replaced the frames by
        those of the project's layers. Ours again."""
        navigation, _action = self._navigation()
        if self._ranges is not None and navigation is not None:
            navigation.setAvailableTemporalRanges(self._ranges)

    def _restore_controller(self):
        navigation, action = self._navigation()
        if self._controller is None or navigation is None:
            return
        mode, extents, duration, fps, ranges, opened = self._controller
        navigation.pause()
        navigation.setNavigationMode(mode)   # first: the map is no longer filtered
        navigation.setTemporalExtents(extents)
        navigation.setFrameDuration(duration)
        navigation.setAvailableTemporalRanges(ranges)
        navigation.setFramesPerSecond(fps)
        if opened and action is not None and action.isChecked():
            action.trigger()   # it was closed

    # -- the end -----------------------------------------------------------------------------

    def _end(self):
        navigation, _action = self._navigation()
        if navigation is not None:
            try:
                navigation.updateTemporalRange.disconnect(self._on_range)
            except (TypeError, RuntimeError):   # not played
                pass
        project = QgsProject.instance()
        for signal, slot in ((project.cleared, self._on_project_cleared),
                             (project.layersAdded, self._apply_ranges)):
            try:
                signal.disconnect(slot)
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
