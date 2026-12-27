"""The script of the manual's screenshots: no QGIS needed for these parts."""

import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import screenshots  # noqa: E402
import screenshots_home as home  # noqa: E402


def test_every_picture_of_the_manual_is_taken():
    source = (ROOT / "scripts" / "screenshots_qgis.py").read_text(encoding="utf-8")
    assert sorted(re.findall(r'@shot\("([\w-]+)"\)', source)) == screenshots.pictures_of_the_docs()


def test_all_or_nothing_for_the_docs(tmp_path, monkeypatch):
    monkeypatch.setattr(screenshots, "languages", lambda: ["en", "fr"])
    monkeypatch.setattr(screenshots.shutil, "which", lambda _name: None)
    docs, taken = tmp_path / "docs", tmp_path / "taken"
    (docs / "images").mkdir(parents=True)
    (docs / "page.md").write_text("![x](images/clean.png) ![](images/icon-a.png)")
    (docs / "page.fr.md").write_text("![x](images/other.png)")
    for lang in ("en", "fr"):
        (taken / lang).mkdir(parents=True)
    (taken / "en" / "clean.png").write_bytes(b"en")
    assert not screenshots.to_docs(taken, docs / "images", docs)
    assert not list((docs / "images").iterdir())
    (taken / "fr" / "clean.png").write_bytes(b"fr")
    assert screenshots.to_docs(taken, docs / "images", docs)
    assert (docs / "images" / "clean.png").read_bytes() == b"en"
    assert (docs / "images" / "clean.fr.png").read_bytes() == b"fr"


@pytest.fixture
def ask():
    server, port = home.serve("fr")
    opener = urllib.request.build_opener(
        urllib.request.ProxyHandler({"http": f"http://127.0.0.1:{port}"}))
    yield lambda url: json.loads(opener.open(url, timeout=5).read())
    server.shutdown()


def test_the_invented_servers(ask):
    api = f"http://{home.ROBOT}/api/v2"
    for capability in ask(f"{api}/robot/capabilities"):
        ask(f"{api}/robot/capabilities/{capability}")
    assert {layer["type"] for layer in ask(f"{api}/robot/state/map")["layers"]} == \
        {"wall", "segment"}
    assert ask(f"http://{home.HOME_ASSISTANT}:8123/api/config")["location_name"] == "Maison"


def test_nothing_else_is_reached(ask):
    """An address of a real network is refused, not looked for."""
    with pytest.raises(urllib.error.HTTPError) as refused:
        ask("http://192.168.1.1/")
    assert refused.value.code == 403


def test_the_robot_stays_on_the_floor():
    for rooms in (["17"], ["16", "18"], ["19", "20"], ["21"]):
        way = home.sampled(home.journey(rooms), 2)
        assert all((round(x), round(y)) in home.FLOOR for x, y in way)
        assert {home.FLOOR[(round(x), round(y))] for x, y in way} >= set(rooms)
