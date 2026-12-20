"""Long jobs shown in the panel's strip (toolbelt/jobs.py)."""

from homeQGIS.toolbelt.jobs import Jobs, percent, summary


def test_start_progress_finish():
    jobs = Jobs()
    jobs.start("boot", "Robot boot", "maintenance", total=4)
    jobs.start("pi_map", "Wi-Fi map from the Pi", "wifi")
    assert [j["key"] for j in jobs.running()] == ["boot", "pi_map"]   # oldest first
    jobs.progress("boot", 1)
    assert percent(jobs.running()[0]) == 25
    assert summary(jobs.running()[0]) == "Robot boot — 25 %"
    assert percent(jobs.running()[1]) is None   # no total: a busy bar
    assert summary(jobs.running()[1]) == "Wi-Fi map from the Pi"
    jobs.finish("boot")
    assert [j["key"] for j in jobs.running()] == ["pi_map"]
    jobs.finish("boot")   # twice: nothing
    jobs.progress("unknown", 3)   # not running: nothing
    assert jobs.is_running("pi_map") and not jobs.is_running("boot")


def test_start_again_updates():
    jobs = Jobs()
    jobs.start("valetudo_update", "Checking", "maintenance")
    jobs.start("valetudo_update", "Downloading")
    running = jobs.running()
    assert len(running) == 1
    assert running[0]["text"] == "Downloading" and running[0]["tab"] == "maintenance"


def test_percent_bounded():
    assert percent({"value": 9, "total": 4}) == 100
    assert percent({"value": 0, "total": 0}) is None
