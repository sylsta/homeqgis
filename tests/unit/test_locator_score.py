"""QGIS's search bar: how typed words match HomeQGIS's entries (gui/locator_filter.py)."""

from homeQGIS.gui.locator_filter import normalize, score


def test_normalize_drops_case_and_accents():
    assert normalize("Salle à Manger ÉTÉ") == "salle a manger ete"


def test_every_word_must_be_found():
    assert score("dock", "Return to dock") > 0
    assert score("dock kitchen", "Return to dock") == 0


def test_words_in_any_order_partial_without_accents():
    assert score("sal nett", "Nettoyer Salle à manger") > 0
    assert score("camera", "Afficher l'onglet Caméra") > 0


def test_keywords_are_searched_too():
    assert score("base", "Return to dock", "dock base return") > 0


def test_starts_of_words_rank_first():
    assert score("wash", "Wash mops") > score("ash", "Wash mops")
    assert score("nett", "Nettoyer Cuisine") > score("cuisine", "Nettoyer Cuisine")


def test_empty_query_matches_nothing():
    assert score("   ", "Anything") == 0
