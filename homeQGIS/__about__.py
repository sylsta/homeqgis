"""The plugin's identity, read from metadata.txt (the single source of it).

As in the Oslandia QGIS plugin template: modules and tests import these names
instead of parsing metadata.txt themselves. No QGIS import here, so the unit tests
can use it without QGIS.
"""

from configparser import ConfigParser
from pathlib import Path

DIR_PLUGIN_ROOT = Path(__file__).parent
_METADATA = ConfigParser(interpolation=None)
_METADATA.read(DIR_PLUGIN_ROOT / "metadata.txt", encoding="utf-8")
__plugin_md__ = dict(_METADATA["general"]) if _METADATA.has_section("general") else {}

__title__ = __plugin_md__.get("name", "")
__version__ = __plugin_md__.get("version", "")
__summary__ = __plugin_md__.get("description", "")
__author__ = __plugin_md__.get("author", "")
__email__ = __plugin_md__.get("email", "")
__license__ = __plugin_md__.get("license", "")
__uri_homepage__ = __plugin_md__.get("homepage", "")      # the user manual
__uri_repository__ = __plugin_md__.get("repository", "")  # the source code
__uri_tracker__ = __plugin_md__.get("tracker", "")
__icon_path__ = DIR_PLUGIN_ROOT / __plugin_md__.get("icon", "")
__qgis_min__ = __plugin_md__.get("qgisminimumversion", "")
__qgis_max__ = __plugin_md__.get("qgismaximumversion", "")
