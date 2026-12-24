"""What a replay shows: the robot going from one recorded position to the next, and
its path drawn behind it.

Two layers in memory, built once from the readings of the day files, then revealed by
QGIS's Temporal Controller alone: pausing, going back and the slider work by themselves.

    Robot   one position per frame, turned the way the robot goes
    Path    a piece of line between two readings, in the colour of the activity, which
            appears when the robot reaches its end

A frame covers one reading or more, never a time when nothing was recorded (on the
dock, between two outings): these are skipped, see frames_by_reading().

Times: whole seconds (the Temporal Controller's filter is no finer), written in the
layers as toolbelt/replay.py's clock() gives them.
"""

import math
import os
from collections import namedtuple

from qgis.PyQt.QtCore import QDateTime, QMetaType
from qgis.core import (Qgis, QgsFeature, QgsField, QgsGeometry, QgsPointXY,
                       QgsSingleSymbolRenderer, QgsVectorLayer)

from ..toolbelt.coords import robot_crs
from ..toolbelt.i18n import tr
from ..toolbelt.replay import clock

# A recorded position: Unix time (whole seconds), centimetres, what it was doing
Reading = namedtuple("Reading", "t x y activity outing")
# What a frame shows: from begin to end (excluded), the reading reached at its end
Frame = namedtuple("Frame", "begin end index")

GAP_S, GAP_CM = 30, 100   # readings further apart than both: nothing known in between
PAUSE_S = 60              # nothing recorded for longer than this: skipped in the replay
TURN_CM = 5               # the heading changes once the robot has moved this much


# -- the readings (no QGIS here: see tests/unit/test_track.py) --------------------------

def clean(readings):
    """Oldest first, one per second (the last one of it)."""
    by_second = {r.t: r for r in sorted(readings, key=lambda r: r.t)}
    return [by_second[t] for t in sorted(by_second)]


def linked(a, b):
    """Whether the robot can be said to have gone from a to b: the same outing, and no
    hole in the recording. (Standing still, it is recorded every 30 s only.)"""
    return a.outing == b.outing and not (
        b.t - a.t > GAP_S and math.hypot(b.x - a.x, b.y - a.y) > GAP_CM)


def headings(readings):
    """The way the robot goes at each reading, in degrees clockwise from the top of the
    map. Before the first move of an outing: that move's."""
    out = []
    first, anchor, heading = 0, None, None   # first reading of the run, last one turned at
    for i, r in enumerate(readings):
        if i == 0 or not linked(readings[i - 1], r):
            first, anchor, heading = i, r, None
        dx, dy = r.x - anchor.x, r.y - anchor.y
        if math.hypot(dx, dy) >= TURN_CM:
            way = math.degrees(math.atan2(dx, dy)) % 360
            if heading is None:
                out[first:i] = [way] * (i - first)
            heading, anchor = way, r
        out.append(heading or 0.0)
    return out


def frames_by_reading(readings, most=None):
    """Frames of the same number of readings each: one, or as many as needed to have at
    most this number of frames."""
    stride = max(1, math.ceil(len(readings) / most)) if most else 1
    frames = []
    for i in range(0, len(readings), stride):
        last = min(i + stride, len(readings)) - 1
        end = readings[last].t + 1
        if last + 1 < len(readings) and readings[last + 1].t - readings[last].t <= PAUSE_S:
            end = readings[last + 1].t
        frames.append(Frame(readings[i].t, end, last))
    return frames


def frames_by_time(readings, start, step):
    """The frames of a regular animation in which something was recorded."""
    frames = {}
    for index, r in enumerate(readings):
        begin = int(start) + (r.t - int(start)) // step * step
        frames[begin] = Frame(begin, begin + step, index)   # the last reading in it
    return [frames[begin] for begin in sorted(frames)]


# -- from the files, to the layers --------------------------------------------------------

def read(path, outing=None):
    """The readings of a day file, of one outing or all."""
    if not os.path.exists(path):
        return []
    layer = QgsVectorLayer(f"{path}|layername=points", "points", "ogr")
    if not layer.isValid():
        return []
    readings = []
    for feature in layer.getFeatures():
        t = feature["time"]
        if not isinstance(t, QDateTime) or not t.isValid() or not feature.hasGeometry() \
                or outing is not None and feature["outing"] != outing:
            continue
        point = feature.geometry().asPoint()
        readings.append(Reading(t.toMSecsSinceEpoch() // 1000, point.x(), point.y(),
                                str(feature["activity"] or "other"),
                                str(feature["outing"] or "")))
    return clean(readings)


def _layer(kind, name, fields, rows, end_field):
    """A layer in memory whose features show from "start" to "end" (or stay)."""
    layer = QgsVectorLayer(kind, name, "memory")
    layer.setCrs(robot_crs())
    layer.dataProvider().addAttributes([QgsField(field, type_) for field, type_ in fields])
    layer.updateFields()
    features = []
    for geometry, values in rows:
        feature = QgsFeature(layer.fields())
        feature.setGeometry(geometry)
        feature.setAttributes(values)
        features.append(feature)
    layer.dataProvider().addFeatures(features)
    layer.updateExtents()
    properties = layer.temporalProperties()
    properties.setMode(Qgis.VectorTemporalMode.FeatureDateTimeStartAndEndFromFields)
    properties.setLimitMode(Qgis.VectorTemporalLimitMode.IncludeBeginExcludeEnd)
    properties.setStartField("start")
    properties.setEndField(end_field)
    properties.setIsActive(True)
    return layer


def robot_layer(readings, frames):
    """The robot, at one position in each frame."""
    from ..map.layers import robot_symbol
    ways = headings(readings)
    rows = []
    for frame in frames:
        r = readings[frame.index]
        rows.append((QgsGeometry.fromPointXY(QgsPointXY(r.x, r.y)),
                     [clock(frame.begin), clock(frame.end), r.activity,
                      round(ways[frame.index], 1)]))
    layer = _layer("Point", tr("Robot"), [
        ("start", QMetaType.Type.QDateTime), ("end", QMetaType.Type.QDateTime),
        ("activity", QMetaType.Type.QString), ("angle", QMetaType.Type.Double)], rows, "end")
    layer.setRenderer(QgsSingleSymbolRenderer(robot_symbol(size=7)))
    return layer


def path_layer(readings, trail_s=0):
    """The path, piece by piece; with trail_s, each piece goes after that many seconds."""
    from .tab import _style
    rows = []
    for a, b in zip(readings, readings[1:]):
        if linked(a, b) and (a.x, a.y) != (b.x, b.y):
            rows.append((QgsGeometry.fromPolylineXY([QgsPointXY(a.x, a.y),
                                                     QgsPointXY(b.x, b.y)]),
                         [clock(b.t), clock(b.t + trail_s), b.activity, b.outing]))
    layer = _layer("LineString", tr("Path"), [
        ("start", QMetaType.Type.QDateTime), ("end", QMetaType.Type.QDateTime),
        ("activity", QMetaType.Type.QString), ("outing", QMetaType.Type.QString)],
        rows, "end" if trail_s else "")
    _style(layer, "segments")
    return layer
