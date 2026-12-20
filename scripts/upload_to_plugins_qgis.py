#!/usr/bin/env python3
"""Upload a plugin zip to plugins.qgis.org (its XML-RPC method plugin.upload, as in
QGIS-Django's plugins/utils/plugin_upload.py). Used by the CI on a version tag.

    OSGEO_USERNAME=... OSGEO_PASSWORD=... python3 scripts/upload_to_plugins_qgis.py ZIP

The account is an OSGeo ID allowed to upload the plugin; the version in the zip's
metadata.txt must not be on the site yet.
"""

import os
import sys
import xmlrpc.client
from urllib.parse import quote

ENDPOINT = "plugins.qgis.org:443/plugins/RPC2/"


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    user, password = os.environ.get("OSGEO_USERNAME"), os.environ.get("OSGEO_PASSWORD")
    if not user or not password:
        print("OSGEO_USERNAME and OSGEO_PASSWORD are needed.")
        return 2
    url = f"https://{quote(user, safe='')}:{quote(password, safe='')}@{ENDPOINT}"
    server = xmlrpc.client.ServerProxy(url)
    with open(sys.argv[1], "rb") as package:
        data = xmlrpc.client.Binary(package.read())
    try:
        plugin_id, version_id = server.plugin.upload(data)
    except xmlrpc.client.ProtocolError as err:   # (the message would show the password)
        print(f"Upload refused: HTTP {err.errcode} {err.errmsg}")
        return 1
    except xmlrpc.client.Fault as err:
        print(f"Upload refused by plugins.qgis.org: {err.faultString}")
        return 1
    print(f"Uploaded: plugin {plugin_id}, version {version_id}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
