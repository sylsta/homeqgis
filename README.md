# HomeQGIS

[![CI](https://github.com/sylsta/homeqgis/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/sylsta/homeqgis/actions/workflows/ci.yml)
[![Documentation](https://readthedocs.org/projects/homeqgis/badge/?version=latest)](https://homeqgis.readthedocs.io/)
[![plugins.qgis.org](https://img.shields.io/badge/plugins.qgis.org-HomeQGIS-589632?logo=qgis)](https://plugins.qgis.org/plugins/homeQGIS/)
[![QGIS](https://img.shields.io/badge/QGIS-3.38%20→%204.99-589632?logo=qgis)](https://qgis.org)
[![Licence: GPL v3+](https://img.shields.io/badge/licence-GPL--3.0--or--later-blue)](LICENSE)
[![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit)](.pre-commit-config.yaml)
[![Downloads](https://img.shields.io/github/downloads/sylsta/homeqgis/total)](https://github.com/sylsta/homeqgis/releases)
[![Platforms](https://img.shields.io/badge/platforms-Linux%20|%20Windows%20|%20macOS-lightgrey)](https://qgis.org/download/)
[![Last commit](https://img.shields.io/github/last-commit/sylsta/homeqgis)](https://github.com/sylsta/homeqgis/commits)

*Domotique* + QGIS: a home control centre in QGIS. It shows and drives a
[Valetudo](https://valetudo.cloud) robot vacuum (through Valetudo's local REST API, no
cloud), the Home Assistant devices of the home, and the servers around them: a
Raspberry Pi, a NUC, Kodi, web services.

Available in English and French (the interface follows QGIS's language).

## In short

- **The robot**: its map as QGIS layers, live; cleaning by room, room group, zone or
  Go to; rooms and no-go zones edited with the QGIS tools; Valetudo's schedule; camera
  with recording; Wi-Fi surveys and maps; consumables and dock; a history of every
  outing, one GeoPackage per day, replayed with the Temporal Controller.
- **The home**: Home Assistant's devices by area or integration, with battery and
  Zigbee link quality, lights and plugs switched; graphs from its history, rooms
  compared, rooms coloured on the map over time.
- **The servers**: Raspberry Pi, Linux and Windows computers, Kodi, web services: a
  frame each with its state and resources; web interface, remote desktop (VNC, RDP)
  and SSH in one click; consoles and logs in QGIS.

## Installation

- **A release:** download `homeQGIS-<version>.zip` from the
  [releases](https://github.com/sylsta/homeqgis/releases), then in QGIS: *Plugins ›
  Manage and Install Plugins › Install from ZIP*. Once published, also from
  plugins.qgis.org (*Plugins › Manage and Install Plugins*, "HomeQGIS").
- **From the sources:** see [CONTRIBUTING.md](CONTRIBUTING.md).

## Documentation

- The user manual: **[homeqgis.readthedocs.io](https://homeqgis.readthedocs.io/)**,
  also inside the plugin (*Plugins › HomeQGIS › User manual*).
- [CHANGELOG.md](CHANGELOG.md): what changed in each version.
- [ROADMAP.md](ROADMAP.md): what may come next.
- [CONTRIBUTING.md](CONTRIBUTING.md): the code, its layout, translations, checks.
- [PUBLISHING.md](PUBLISHING.md): branches, versions and releases.

## Licence

GPL 3 or later: see [LICENSE](LICENSE).
