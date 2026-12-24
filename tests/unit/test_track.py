"""The replay's frames and headings (history/track.py): no QGIS needed."""

from homeQGIS.history import track
from homeQGIS.history.track import Reading


def walk(times, outing="a", step=10):
    return [Reading(t, i * step, 0, "cleaning", outing) for i, t in enumerate(times)]


def test_clean_sorts_and_keeps_one_per_second():
    readings = [Reading(5, 1, 0, "", ""), Reading(3, 2, 0, "", ""), Reading(5, 3, 0, "", "")]
    assert [(r.t, r.x) for r in track.clean(readings)] == [(3, 2), (5, 3)]


def test_no_line_over_a_hole_nor_between_outings():
    a = Reading(0, 0, 0, "", "o1")
    assert track.linked(a, Reading(2, 50, 0, "", "o1"))
    assert track.linked(a, Reading(60, 5, 0, "", "o1"))        # it stood still
    assert not track.linked(a, Reading(60, 500, 0, "", "o1"))  # a hole
    assert not track.linked(a, Reading(2, 50, 0, "", "o2"))


def test_headings():
    points = [(0, 0), (0, 0), (0, 50), (50, 50), (51, 50), (50, 0)]
    readings = [Reading(i, x, y, "", "") for i, (x, y) in enumerate(points)]
    # up (also before the first move), right, still right (1 cm is not a turn), down
    assert track.headings(readings) == [0, 0, 0, 90, 90, 180]


def test_headings_of_an_outing_that_never_moves():
    readings = [Reading(0, 0, 0, "", "o1"), Reading(1, 0, 0, "", "o1"),
                Reading(2, 0, 0, "", "o2"), Reading(3, 9, 0, "", "o2")]
    assert track.headings(readings) == [0, 0, 90, 90]


def test_a_frame_per_reading():
    frames = track.frames_by_reading(walk([0, 2, 4, 4000, 4002]))
    assert [(f.begin, f.end, f.index) for f in frames] == [
        (0, 2, 0), (2, 4, 1), (4, 5, 2), (4000, 4002, 3), (4002, 4003, 4)]   # no dead time


def test_at_most_so_many_frames():
    readings = walk(range(0, 2000, 2))
    frames = track.frames_by_reading(readings, 300)
    assert len(frames) == 250 and frames[-1].index == 999
    assert all(a.end == b.begin for a, b in zip(frames, frames[1:]))
    assert len(track.frames_by_reading(readings[:50], 300)) == 50


def test_frames_by_time_skip_the_empty_ones():
    frames = track.frames_by_time(walk([100, 105, 131]), 100.7, 10)
    assert [tuple(f) for f in frames] == [(100, 110, 1), (130, 140, 2)]
