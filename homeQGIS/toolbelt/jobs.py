"""Long jobs in progress, shown in the panel's strip whatever tab is open.

A part of the plugin that starts something long says so here, and the strip
shows it with a small progress bar until it ends:

    jobs().start("pi_map", tr("Wi-Fi map from the Pi"), tab="wifi")
    jobs().progress("boot", 2, 5)          # a known number of steps: 2 / 5, 40 %
    jobs().finish("pi_map")

Without a total the bar shows that it works, with no percentage (Valetudo's
updater, for one, does not say how far its download is: see valetudo/box.py).
tab is the panel's tab a click on the bar opens. Starting a job already running
updates it. The jobs are kept for the QGIS session only.
"""

import time

from qgis.PyQt.QtCore import QObject, pyqtSignal


class Jobs(QObject):
    changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._jobs = {}   # key -> {"text", "tab", "value", "total", "since"}, in start order

    def start(self, key, text, tab=None, total=0):
        """A job begins (or, already running, gets this text and tab)."""
        job = self._jobs.get(key)
        if job is None:
            self._jobs[key] = {"key": key, "text": text, "tab": tab, "value": 0,
                               "total": max(0, int(total or 0)), "since": time.monotonic()}
        else:
            job.update(text=text, tab=tab or job["tab"])
            if total:
                job["total"] = int(total)
        self.changed.emit()

    def progress(self, key, value, total=None, text=None):
        """How far a running job is: value out of total (steps, bytes…)."""
        job = self._jobs.get(key)
        if job is None:
            return
        job["value"] = max(0, int(value))
        if total is not None:
            job["total"] = max(0, int(total))
        if text:
            job["text"] = text
        self.changed.emit()

    def finish(self, key):
        if self._jobs.pop(key, None) is not None:
            self.changed.emit()

    def running(self):
        """The jobs in progress, oldest first: dicts with key, text, tab, value, total."""
        return list(self._jobs.values())

    def is_running(self, key):
        return key in self._jobs


def percent(job):
    """A job's percentage (0-100), or None when its total is not known."""
    if not job.get("total"):
        return None
    return max(0, min(100, round(100 * job["value"] / job["total"])))


def summary(job):
    """One line for a job: its text, and how far it is when that is known."""
    share = percent(job)
    return job["text"] if share is None else f"{job['text']} — {share} %"


_jobs = None


def jobs():
    """The plugin's one list of jobs."""
    global _jobs
    if _jobs is None:
        _jobs = Jobs()
    return _jobs
