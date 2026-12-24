"""Which video goes with a replay, and which of its images with a moment."""

from datetime import datetime

from homeQGIS.camera import replay_video as rv
from homeQGIS.camera.replay_video import Video

T = datetime(2026, 12, 24, 18, 30, 0).timestamp()


def test_the_name_says_when():
    assert rv.asked_at("/a/videos/valetudo_job_20261224_183000.mp4") == T
    assert rv.asked_at("/20261224_183000/holidays.mp4") is None
    assert rv.asked_at("valetudo_job_20269924_183000.mp4") is None


def test_candidates():
    before, during = Video("a", T - 900, T - 300), Video("b", T - 60, T + 600)
    copied, after = Video("c", T - 3600, T + 9e6), Video("d", T + 5000, T + 6000)
    assert rv.candidates([after, during, copied, before], T, T + 1000) == [copied, during]


def test_filmed_from():
    # The first image came 4 s after the recording was asked for
    assert rv.filmed_from(Video("a", T, T + 604), 600) == T + 4
    # Copied since: only the name counts
    assert rv.filmed_from(Video("a", T, T + 9e6), 600) == T


def test_image_at():
    times = [10, 12, 14, 60]
    assert [rv.image_at(times, t) for t in (9, 10, 13.9, 20, 21, 60)] == [None, 0, 1, 2, None, 3]


def test_duration_of():
    assert rv.duration_of("frame=1\nout_time_us=2000000\nout_time_us=3500000\nprogress=end") == 3.5
    assert rv.duration_of("out_time_us=N/A") is None
