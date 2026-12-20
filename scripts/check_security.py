#!/usr/bin/env python3
"""The security checks plugins.qgis.org runs on an uploaded version, run here first.

The site scans each version with Bandit and detect-secrets, and blocks the version
(no approval, no download) on their critical findings. The findings that blocked
0.4.1 were Bandit's "hardcoded password" tests (B105, B106, B107: a name such as
TOKEN or PASSWORD given a string, even a settings key) and B103 (a file made
executable by everyone). This script fails on those, and on anything
detect-secrets reports, so that a release is not blocked after its upload.

Bandit's other findings (subprocess calls, /tmp paths on the robot…) are shown by
the site but did not block; run `bandit -r homeQGIS` to see them.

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
BLOCKING_TESTS = "B103,B105,B106,B107"


def bandit():
    """Bandit's blocking findings, as lines."""
    result = subprocess.run(
        ["bandit", "-r", PACKAGE, "-q", "-t", BLOCKING_TESTS, "-f", "custom",
         "--msg-template", "{relpath}:{line} {test_id} {msg}"],
        cwd=ROOT, capture_output=True, text=True)
    return [line for line in result.stdout.splitlines() if line.strip()]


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
        print("plugins.qgis.org would block this version: rename the names involved "
              "(e.g. *_TOKEN, *_PASSWORD) or fix the permissions.", file=sys.stderr)
        return 1
    print("Security checks of plugins.qgis.org: nothing blocking")
    return 0


if __name__ == "__main__":
    sys.exit(main())
