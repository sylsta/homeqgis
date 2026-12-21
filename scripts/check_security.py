#!/usr/bin/env python3
"""The security checks plugins.qgis.org runs on an uploaded version, run here first.

The site scans each version with Bandit and detect-secrets, and blocks the version
(no approval, no download) as soon as Bandit reports anything but its "info"
findings: 0.4.1 was blocked by its "hardcoded password" tests (B105, B107: a name
such as TOKEN or PASSWORD given a string, even a settings key) and B103 (a file
made executable by everyone), 0.4.3 by its subprocess and /tmp warnings (B603,
B607, B108). This script fails on any Bandit finding and on anything
detect-secrets reports, so that a release is not blocked after its upload.

Bandit reads homeQGIS/.bandit, the checks skipped after review (with why); the
site reads the same file at the top of the plugin zip.

Needs bandit and detect-secrets (requirements/testing.txt); skipped, with a
message, when they are not installed.

Usage: python3 scripts/check_security.py
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = "homeQGIS"
# Bandit tests the site does not run (absent from its findings and from its rules
# that can be skipped): B404, "import subprocess", only a reminder
NOT_RUN_BY_THE_SITE = {"B404"}


def bandit():
    """Bandit's findings (with the checks skipped by homeQGIS/.bandit), as lines."""
    result = subprocess.run(
        ["bandit", "-r", PACKAGE, "-q", "--ini", f"{PACKAGE}/.bandit", "-f", "custom",
         "--msg-template", "{relpath}:{line} {test_id} {msg}"],
        cwd=ROOT, capture_output=True, text=True)
    return [line for line in result.stdout.splitlines()
            if line.strip() and line.split()[1] not in NOT_RUN_BY_THE_SITE]


def detect_secrets():
    """What detect-secrets finds, as lines."""
    result = subprocess.run(["detect-secrets", "scan", PACKAGE], cwd=ROOT,
                            capture_output=True, text=True, check=True)
    found = json.loads(result.stdout).get("results", {})
    return [f"{path}:{item['line_number']} {item['type']}"
            for path, items in found.items() for item in items]


def main():
    missing = [tool for tool in ("bandit", "detect-secrets") if shutil.which(tool) is None]
    if missing:
        print(f"{', '.join(missing)} not found: security checks not run "
              "(requirements/testing.txt).")
        return 0
    found = bandit() + detect_secrets()
    for line in found:
        print(f"security: {line}", file=sys.stderr)
    if found:
        print("plugins.qgis.org would block this version: fix the code (e.g. rename "
              "*_TOKEN or *_PASSWORD names, run programs by their full path) or, for a "
              "reviewed false alarm, skip the check in homeQGIS/.bandit, saying why.",
              file=sys.stderr)
        return 1
    print("Security checks of plugins.qgis.org: nothing blocking")
    return 0


if __name__ == "__main__":
    sys.exit(main())
