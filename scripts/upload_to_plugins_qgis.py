#!/usr/bin/env python3
"""Upload a plugin zip to plugins.qgis.org with its REST API and a plugin token.
Used by the CI on a version tag.

    QGIS_PLUGIN_TOKEN=... python3 scripts/upload_to_plugins_qgis.py ZIP

The token is made on the plugin's page on plugins.qgis.org (Tokens tab); it can
only upload versions of that plugin. The version in the zip's metadata.txt must
not be on the site yet.

Why the REST API and not XML-RPC (plugin.upload): an XML-RPC upload cannot say
which security rules to skip, so the site skips every skippable rule for it, and
lists them all on the version's Security tab as "skipped by developer" (QGIS
Plugins Website, qgis-app/plugins/api.py). The REST API takes the rules to skip
as skip_security_rules fields: none are sent here, so every rule is applied; the
reviewed false alarms are suppressed by homeQGIS/.bandit only, which says why.

The request is made by curl, exactly as the command that uploaded 0.4.5 by hand:
the same request made with Python's urllib from the CI was refused (HTTP 403, no
message), for a reason the site did not say. The token goes to curl on its
standard input (-H @-), not on its command line. The endpoint, its Bearer
authentication and its fields follow the site's source (qgis-app/plugins/urls.py:
api/<package>/version/add/, decorators.py, forms.py: PluginVersionForm); its
answer is JSON (views.py: _version_create_or_update).
"""

import json
import os
import shutil
import subprocess
import sys
import zipfile

SITE = "https://plugins.qgis.org"


def package_name(path):
    """The plugin's folder name in the zip (its name on the site)."""
    with zipfile.ZipFile(path) as archive:
        return archive.namelist()[0].split("/")[0]


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    token = os.environ.get("QGIS_PLUGIN_TOKEN", "").strip()
    if not token:
        print("QGIS_PLUGIN_TOKEN is needed (the plugin's Tokens tab on plugins.qgis.org).")
        return 2
    curl = shutil.which("curl")
    if not curl:
        print("curl not found.")
        return 2
    path = sys.argv[1]
    url = f"{SITE}/plugins/api/{package_name(path)}/version/add/"
    # No skip_security_rules field: every rule of the site is applied
    result = subprocess.run(
        [curl, "-sS", "-X", "POST", "-H", "@-", "-F", f"package=@{path}",
         "-w", "\n%{http_code}", url],
        input=f"Authorization: Bearer {token}\n", capture_output=True, text=True)
    if result.returncode != 0:
        print(f"plugins.qgis.org could not be reached: {result.stderr.strip()}")
        return 1
    body, _, status = result.stdout.rpartition("\n")
    try:
        answer = json.loads(body)
    except ValueError:
        answer = {}
    if status != "201" or not answer.get("success"):
        text = " ".join(body.split())[:1000]
        print(f"Upload refused by plugins.qgis.org: HTTP {status}: {text or '(empty answer)'}")
        return 1
    print(f"Uploaded: version {answer.get('version')} (plugin {answer.get('plugin_id')}, "
          f"version {answer.get('version_id')})")
    print(f"Security scan: {SITE}{answer.get('scan_url', '')}")
    for warning in answer.get("warnings", []):
        print(f"Warning from plugins.qgis.org: {warning}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
