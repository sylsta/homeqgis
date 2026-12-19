"""metadata.txt: the keys plugins.qgis.org needs, and values that follow the project's
rules (version X.Y.Z or X.Y.dev, GPL 3 or later, links, changelog from CHANGELOG.md)."""

import re
import subprocess
import sys
from pathlib import Path

from homeQGIS import __about__

ROOT = Path(__file__).resolve().parents[2]
REQUIRED = ("name", "qgisminimumversion", "description", "about", "version", "author",
            "email", "repository", "license")


def test_required_keys():
    missing = [key for key in REQUIRED if not __about__.__plugin_md__.get(key)]
    assert not missing, f"metadata.txt lacks {missing}"


def test_version_format():
    assert re.fullmatch(r"\d+\.\d+\.(\d+|dev)", __about__.__version__), __about__.__version__


def test_qgis_range():
    assert __about__.__qgis_min__ == "3.38"
    assert __about__.__qgis_max__ == "4.99"


def test_licence():
    assert __about__.__license__ == "GPL-3.0-or-later"
    assert "Version 3" in (ROOT / "LICENSE").read_text(encoding="utf-8")[:200]


def test_links():
    assert __about__.__uri_homepage__.startswith("https://homeqgis.readthedocs.io")
    assert __about__.__uri_repository__ == "https://github.com/sylsta/homeqgis"
    assert __about__.__uri_tracker__.startswith(__about__.__uri_repository__)


def test_icon_exists():
    assert __about__.__icon_path__.is_file()


def test_no_comment_in_metadata():
    lines = (ROOT / "homeQGIS" / "metadata.txt").read_text(encoding="utf-8").splitlines()
    assert not [line for line in lines if line.lstrip().startswith(("#", ";"))]


def test_changelog_copied():
    result = subprocess.run([sys.executable, str(ROOT / "scripts" / "changelog_to_metadata.py"),
                             "--check"], capture_output=True, text=True)
    assert result.returncode == 0, result.stdout
