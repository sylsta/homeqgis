"""The robot's video during a replay, in the Camera tab in place of the live view.

The replay of an outing (history/tab.py) goes much faster than the video: a player
could not follow it, pause with it nor go back with its slider. So the images are
taken out of the video, one every 2 s or so (its key images: camera/recorder.py), which
ffmpeg does several hundred times faster than the video plays, and the one of the moment
the map shows is displayed.

When an image was filmed: the name of the file says when its recording was asked for,
but the first image may come seconds later. The file was last written when the recording
ended, so its start is that time less its duration; kept if the name agrees, else (a file
copied since, for instance) the name alone counts.
"""

import bisect
import os
import re
import tempfile
from collections import namedtuple
from datetime import datetime

from qgis.PyQt.QtCore import QProcess, Qt, QTimer, pyqtSignal
from qgis.PyQt.QtGui import QImage, QPixmap
from qgis.PyQt.QtWidgets import QLabel, QPushButton, QSizePolicy, QVBoxLayout, QWidget

from .stream import find_ffmpeg
from ..toolbelt.i18n import tr
from ..toolbelt.replay import replay
from ..toolbelt.settings import load_settings

NAME = re.compile(r"(\d{8})_(\d{6})")   # valetudo_job_20261224_183000.mp4
LATE_S = 15        # the first image comes at most this long after the recording was asked for
LONGEST_S = 24 * 3600
MARGIN_S = 4       # taken out before and after the replay: more than between two images
HOLD_S = 6         # an image is shown for this long at most: beyond, nothing was filmed
WIDTH = 640
POLL_MS = 200      # new images looked for this often

# A video that may show the replay. asked: Unix time in its name; ended: last written
Video = namedtuple("Video", "path asked ended")


# -- which video, and when it was filmed (no QGIS here: tests/unit/test_replay_video.py) --

def asked_at(path):
    """When the recording was asked for, from the file's name, or None."""
    match = NAME.search(os.path.basename(path))
    if match is None:
        return None
    try:
        return datetime.strptime("".join(match.groups()), "%Y%m%d%H%M%S").timestamp()
    except ValueError:
        return None


def candidates(videos, start, end):
    """The videos that may have filmed something from start to end, oldest first."""
    found = []
    for video in videos:
        # Written before it was asked for, or days after: the date of the file is wrong
        known = 0 <= video.ended - video.asked <= LONGEST_S
        if video.asked < end and (video.ended if known else video.asked + LONGEST_S) > start:
            found.append(video)
    return sorted(found, key=lambda v: v.asked)


def filmed_from(video, duration):
    """When the first image was filmed (Unix time)."""
    start = video.ended - duration
    return start if 0 <= start - video.asked <= LATE_S else video.asked


def image_at(times, t):
    """The index of the image to show at t, or None: the last one filmed by then,
    unless it is too old."""
    index = bisect.bisect_right(times, t) - 1
    return index if index >= 0 and t - times[index] <= HOLD_S else None


def duration_of(progress):
    """The duration (s) in what "ffmpeg -progress" says, or None."""
    found = re.findall(r"^out_time_us=(\d+)", progress, re.MULTILINE)
    return int(found[-1]) / 1e6 if found else None


def probe_arguments(path):
    """Reads the file through without decoding it. (Its header does not say the duration:
    a fragmented MP4.)"""
    return ["-hide_banner", "-loglevel", "error", "-progress", "pipe:1", "-i", path,
            "-map", "0:v:0", "-c", "copy", "-f", "null", "-"]


def images_arguments(path, skip, length, folder):
    """The key images from skip (s) on, in files named by their time after it, in ms."""
    return ["-hide_banner", "-loglevel", "error", "-skip_frame", "nokey",
            "-ss", f"{skip:.3f}", "-i", path, "-t", f"{length:.3f}", "-an",
            "-vf", f"settb=1/1000,scale={WIDTH}:-2", "-fps_mode", "passthrough",
            "-enc_time_base", "1:1000", "-q:v", "5", "-f", "image2", "-frame_pts", "1",
            os.path.join(folder, "%d.jpg")]


# -- the view -----------------------------------------------------------------------------

class ReplayVideo(QWidget):
    found = pyqtSignal()        # a video shows (part of) the replay: time to show this view
    notFound = pyqtSignal(str)  # none does; why
    imageShown = pyqtSignal(QImage)   # for the full screen window

    def __init__(self, parent=None):
        super().__init__(parent)
        self._waiting = []      # videos still to look at
        self._video = None      # the one ffmpeg is reading
        self._process = None
        self._folder = None     # of the images of the video being read
        self._origin = 0        # Unix time of the time 0 in the names of its images
        self._temporary = None  # the folder of all the images, deleted with the replay
        self._times, self._paths = [], []   # the images so far, in order
        self._span = (0, 0)
        self._now = None        # the time shown by the map
        self._image, self._shown = None, None
        self._found = False
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.video = QLabel()
        self.video.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.video.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.video.setStyleSheet("background-color: black; color: #bdbdbd;")
        layout.addWidget(self.video)
        self.lbl_status = QLabel()
        self.lbl_status.setWordWrap(True)
        layout.addWidget(self.lbl_status)
        self.btn_stop = QPushButton(tr("Stop the replay"))
        self.btn_stop.setToolTip(tr("Stop the replay and put the map back as it was"))
        self.btn_stop.clicked.connect(replay().stop)
        layout.addWidget(self.btn_stop)
        self._poll = QTimer(self)
        self._poll.setInterval(POLL_MS)
        self._poll.timeout.connect(self._list_images)
        replay().moved.connect(self._on_moved)

    def is_active(self):
        """Whether a video goes with the replay in progress."""
        return self._found

    def start(self, paths, start, end):
        """Look among these files for the videos of a replay (Unix times)."""
        self.stop()
        videos = []
        for path in paths:
            asked = asked_at(path)
            if asked is not None:
                try:
                    videos.append(Video(path, asked, os.path.getmtime(path)))
                except OSError:   # deleted meanwhile
                    pass
        self._waiting, self._span = candidates(videos, start, end), (start, end)
        if not self._waiting:
            self.notFound.emit(tr("No video of it."))
            return
        self._program = find_ffmpeg(load_settings()["ffmpeg"])
        if not self._program:
            self._waiting = []
            self.notFound.emit(tr("It was filmed, but ffmpeg was not found: install it or set "
                                  "its path in the settings to see the video."))
            return
        self._temporary = tempfile.TemporaryDirectory(prefix="homeqgis_replay_")
        self._next()

    def stop(self):
        """The replay is over: ffmpeg stopped, the images deleted."""
        self._poll.stop()
        self._waiting, self._found = [], False
        process, self._process = self._process, None
        if process is not None:
            process.finished.disconnect()
            process.errorOccurred.disconnect()
            process.kill()
            process.waitForFinished(1000)
            process.deleteLater()
        if self._temporary is not None:
            try:
                self._temporary.cleanup()
            except OSError:   # a file still held (Windows): left to the system
                pass
            self._temporary = None
        self._folder, self._times, self._paths = None, [], []
        self._now = self._image = self._shown = None
        self.video.clear()
        self.lbl_status.setText("")

    def shutdown(self):
        try:
            replay().moved.disconnect(self._on_moved)
        except (TypeError, RuntimeError):
            pass
        self.stop()

    # -- reading the videos: one after the other, its duration then its images -------------

    def _run(self, arguments, done):
        process = self._process = QProcess(self)
        process.finished.connect(lambda *_: self._ended(process, done))
        process.errorOccurred.connect(
            lambda error: error == QProcess.ProcessError.FailedToStart
            and self._ended(process, done))
        process.start(self._program, arguments)

    def _ended(self, process, done):
        if process is not self._process:
            return
        self._process = None
        output = bytes(process.readAllStandardOutput()).decode("utf-8", "replace")
        process.deleteLater()
        done(output)

    def _next(self, _output=""):
        self._list_images()   # the last one of the video just read
        self._folder = None
        if self._waiting:
            self._video = self._waiting.pop(0)
            self._run(probe_arguments(self._video.path), self._on_duration)
            return
        self._poll.stop()
        if not self._found:
            self.notFound.emit(tr("No video of it."))

    def _on_duration(self, output):
        duration = duration_of(output)
        start, end = self._span
        origin = filmed_from(self._video, duration) if duration else 0
        if not duration or origin >= end or origin + duration <= start:
            self._next()   # unreadable, or of another moment after all
            return
        skip = max(0, start - MARGIN_S - origin)
        self._origin = origin + skip
        self._folder = tempfile.mkdtemp(dir=self._temporary.name)
        self._run(images_arguments(self._video.path, skip, end + MARGIN_S - self._origin,
                                   self._folder), self._next)
        self._poll.start()
        if not self._found:
            self._found = True
            self.found.emit()
        self._update()

    def _list_images(self):
        """The images written since the last time. The newest may not be complete while
        ffmpeg is at work."""
        if self._folder is None:
            return
        known = set(self._paths)
        names = sorted((n for n in os.listdir(self._folder) if n.endswith(".jpg")),
                       key=lambda n: int(n[:-4]))
        for name in names if self._process is None else names[:-1]:
            path = os.path.join(self._folder, name)
            if path not in known:
                t = self._origin + int(name[:-4]) / 1000
                index = bisect.bisect_right(self._times, t)
                self._times.insert(index, t)
                self._paths.insert(index, path)
        self._update()

    # -- the image of the moment -------------------------------------------------------------

    def _on_moved(self, t):
        self._now = t
        if self._found:
            self._update()

    def _update(self):
        if self._now is None or not self._found:
            return
        index = image_at(self._times, self._now)
        if index is None:
            self._image = self._shown = None
            self.video.setText(tr("Reading the video…") if self._process is not None
                               else tr("Not filmed at this moment"))
        elif self._paths[index] != self._shown:
            image = QImage(self._paths[index])
            if not image.isNull():
                self._image, self._shown = image, self._paths[index]
                self._fit()
                self.imageShown.emit(image)
        self.lbl_status.setText(tr("Replay · {time}").format(
            time=datetime.fromtimestamp(self._now).strftime("%d/%m %H:%M:%S")))

    def _fit(self):
        """The view's height follows the panel's width, at the video's proportions."""
        image = self._image
        aspect = image.height() / image.width() if image is not None else 9 / 16
        self.video.setFixedHeight(max(120, int(self.width() * aspect)))
        if image is not None:
            self.video.setPixmap(QPixmap.fromImage(image).scaled(
                self.video.size(), Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._fit()
