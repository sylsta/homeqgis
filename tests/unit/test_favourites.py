"""Favourite cleanings (toolbelt/favourites.py): kept per robot, rooms found again by id
or by name."""

import pytest

from homeQGIS.toolbelt import favourites


class FakeSettings:
    store = {}

    def value(self, key, default=None, type=None):
        return self.store.get(key, default)

    def setValue(self, key, value):   # noqa: N802 (Qt's name)
        self.store[key] = value


@pytest.fixture(autouse=True)
def settings(monkeypatch):
    FakeSettings.store = {}
    monkeypatch.setattr(favourites, "QgsSettings", FakeSettings)


def test_saved_per_robot():
    favourites.save("r1", favourites.make("Kitchen", [("1", "Kitchen")], 2, {"Fan": "max"}))
    favourites.save("r2", favourites.make("Hall", [("3", "Hall")], 1, {}))
    assert [f["name"] for f in favourites.load("r1")] == ["Kitchen"]
    assert favourites.load("r1")[0]["passes"] == 2
    assert favourites.load("r1")[0]["presets"] == {"Fan": "max"}


def test_replace_rename_remove():
    favourites.save("r1", favourites.make("A", [("1", "Kitchen")], 1, {}))
    favourites.save("r1", favourites.make("A", [("2", "Hall")], 1, {}), replace_name="A")
    assert favourites.load("r1")[0]["rooms"] == [["2", "Hall"]]
    favourites.rename("r1", "A", "B")
    assert [f["name"] for f in favourites.load("r1")] == ["B"]
    favourites.remove("r1", "B")
    assert favourites.load("r1") == []


def test_rooms_by_id_then_by_name():
    favourite = favourites.make("F", [("1", "Kitchen"), ("9", "Hall"), ("7", "Attic")], 1, {})
    segments = [("1", "Kitchen"), ("4", "hall ")]   # Hall renumbered, Attic gone
    assert favourites.resolve_rooms(favourite, segments) == ["1", "4"]


def test_broken_settings_give_no_favourite():
    FakeSettings.store[favourites.KEY_FAVOURITES] = "not json"
    assert favourites.load("r1") == []
