#!/usr/bin/env python3
"""Check a plugin zip as plugins.qgis.org does before accepting it.

The checks follow QGIS-Django's qgis-app/plugins/validator.py (the site's
validator), so that a release is not refused at upload time:

- one top folder, the package, with __init__.py, metadata.txt and LICENSE in it
  (LICENSE has been required since June 2024);
- no path going up (..) or starting at /, no .pyc file, no __pycache__, .git or
  __MACOSX folder;
- metadata.txt has a [general] section with the required keys (name,
  description, version, qgisMinimumVersion, author, email, about, tracker,
  repository), and tracker, repository and homepage are http(s) addresses;
- the author name has no slash;
- the zip is not damaged.

(The site also checks that the addresses answer; that needs the network and is
left to it.)

Usage: python3 scripts/check_package.py dist/homeQGIS-X.Y.Z.zip
"""

import configparser
import re
import sys
import zipfile
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent

REQUIRED = ("name", "description", "version", "qgisMinimumVersion", "author", "email",
            "about", "tracker", "repository")
FORBIDDEN_DIRS = ("__MACOSX", ".git", "__pycache__")


def problems(path):
    """The reasons plugins.qgis.org would refuse the zip (empty: accepted)."""
    found = []
    try:
        archive = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile):
        return [f"{path}: not a zip file"]
    with archive:
        names = archive.namelist()
        for name in names:
            if ".." in name or name.startswith("/"):
                found.append(f"path information in the zip: {name}")
            if ".pyc" in name:
                found.append(f".pyc file in the zip: {name}")
            for folder in FORBIDDEN_DIRS:
                if folder in name.split("/"):
                    found.append(f"{folder} folder in the zip: {name}")
        bad = archive.testzip()
        if bad:
            found.append(f"damaged file in the zip: {bad}")
        tops = {name.split("/")[0] for name in names}
        if len(tops) != 1 or "/" not in names[0]:
            return found + [f"one top folder expected, found: {', '.join(sorted(tops))}"]
        package = tops.pop()
        if not re.match(r"^[A-Za-z][A-Za-z0-9_-]+$", package):
            found.append(f"package name not accepted: {package}")
        for required in ("__init__.py", "metadata.txt", "LICENSE"):
            if f"{package}/{required}" not in names:
                found.append(f"{package}/{required} missing")
        # Bandit's configuration, read by the site's security scan from the top of the
        # package (scripts/check_security.py): in the zip if the package has one
        if (ROOT / package / ".bandit").exists() and f"{package}/.bandit" not in names:
            found.append(f"{package}/.bandit missing (the security scan reads it)")
        if f"{package}/metadata.txt" in names:
            parser = configparser.ConfigParser()
            parser.optionxform = str
            try:
                parser.read_string(archive.read(f"{package}/metadata.txt").decode("utf-8"))
            except (configparser.Error, UnicodeDecodeError) as exc:
                return found + [f"metadata.txt unreadable: {exc}"]
            if not parser.has_section("general"):
                return found + ["metadata.txt has no [general] section"]
            general = dict(parser.items("general"))
            found += [f"metadata.txt: {key} missing" for key in REQUIRED if key not in general]
            for key in ("tracker", "repository", "homepage"):
                url = urlparse(general.get(key, "") or "")
                if key in general and not (url.scheme in ("http", "https") and url.netloc):
                    found.append(f"metadata.txt: {key} is not an address: {general[key]}")
            if "/" in general.get("author", ""):
                found.append("metadata.txt: the author name has a slash")
    return found


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__.strip().splitlines()[-1])
    found = problems(sys.argv[1])
    for problem in found:
        print(f"{sys.argv[1]}: {problem}", file=sys.stderr)
    if found:
        sys.exit(1)
    print(f"{sys.argv[1]}: as plugins.qgis.org expects it")


if __name__ == "__main__":
    main()
