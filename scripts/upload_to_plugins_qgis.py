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

The endpoint, its Bearer authentication and its fields follow the site's source
(qgis-app/plugins/urls.py: api/<package>/version/add/, decorators.py,
forms.py: PluginVersionForm), its answer is JSON (views.py: _version_create_or_update).
"""

import json
import os
import sys
import uuid
import zipfile
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

SITE = "https://plugins.qgis.org"


def package_name(path):
    """The plugin's folder name in the zip (its name on the site)."""
    with zipfile.ZipFile(path) as archive:
        return archive.namelist()[0].split("/")[0]


def multipart(fields, files):
    """A multipart/form-data body: (content type, bytes)."""
    boundary = uuid.uuid4().hex
    parts = []
    for name, value in fields:
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"'
                     f"\r\n\r\n{value}\r\n".encode())
    for name, filename, data in files:
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"; '
                     f'filename="{filename}"\r\nContent-Type: application/zip\r\n\r\n'
                     .encode() + data + b"\r\n")
    parts.append(f"--{boundary}--\r\n".encode())
    return f"multipart/form-data; boundary={boundary}", b"".join(parts)


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    token = os.environ.get("QGIS_PLUGIN_TOKEN", "").strip()
    if not token:
        print("QGIS_PLUGIN_TOKEN is needed (the plugin's Tokens tab on plugins.qgis.org).")
        return 2
    path = sys.argv[1]
    with open(path, "rb") as package:
        data = package.read()
    # No skip_security_rules field: every rule of the site is applied
    content_type, body = multipart([], [("package", os.path.basename(path), data)])
    request = Request(f"{SITE}/plugins/api/{package_name(path)}/version/add/", data=body,
                      method="POST", headers={"Authorization": f"Bearer {token}",
                                              "Content-Type": content_type,
                                              "Accept": "application/json",
                                              "User-Agent": "homeqgis-release"})
    try:
        with urlopen(request, timeout=300) as response:
            answer = json.loads(response.read().decode("utf-8") or "{}")
    except HTTPError as err:
        # The whole answer, whatever its form: the site's JSON ({"error": …,
        # "errors": …}), its plain "Invalid token" (HTTP 403), or a page from a
        # server in front of it
        text = " ".join(err.read().decode("utf-8", "replace").split())[:1000]
        print(f"Upload refused by plugins.qgis.org: HTTP {err.code} {err.reason}: "
              f"{text or '(empty answer)'}")
        server = err.headers.get("Server", "") if err.headers else ""
        if server:
            print(f"Answered by: {server}")
        return 1
    except URLError as err:
        print(f"plugins.qgis.org could not be reached: {err.reason}")
        return 1
    if not answer.get("success"):
        print(f"Upload refused by plugins.qgis.org: {answer}")
        return 1
    print(f"Uploaded: version {answer.get('version')} (plugin {answer.get('plugin_id')}, "
          f"version {answer.get('version_id')})")
    print(f"Security scan: {SITE}{answer.get('scan_url', '')}")
    for warning in answer.get("warnings", []):
        print(f"Warning from plugins.qgis.org: {warning}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
