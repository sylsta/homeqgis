"""The settings' search box (gui/settings_search.py): how a query matches a text."""

from homeQGIS.gui.settings_search import matches, normalize


def test_normalize():
    assert normalize("<b>Chemin de</b>&nbsp;FFmpeg  é") == "chemin de ffmpeg e"


def test_every_word_anywhere():
    text = normalize("Speaker volume (with a test sound)")
    assert matches("volume", text)
    assert matches("sound vol", text)
    assert not matches("volume camera", text)
    assert not matches("  ", text)


def test_accents_ignored():
    assert matches("jeton", normalize("Jeton d'accès"))
    assert matches("acces", normalize("Jeton d'accès"))
