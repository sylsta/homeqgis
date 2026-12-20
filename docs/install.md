# Installation

## Requirements

- **QGIS 3.38 or newer** (Qt 5 or Qt 6).
- A robot vacuum running **[Valetudo](https://valetudo.cloud)**, reachable on your
  network.
- Optional, depending on what you use:

| For | You need |
|---|---|
| Camera, video recording | **ffmpeg** (5.1 or newer, with libx264 for recording) |
| Reboot, consoles, logs, server status | an **SSH client** and key-based login to the machines |
| Home section, sensors on the map | a **Home Assistant** long-lived access token |
| Remote desktop | a VNC or RDP program (Remmina, TigerVNC, xfreerdp, mstsc…) |

## From a release (recommended)

1. On the [repository's releases](https://github.com/sylsta/homeqgis/releases),
   download `homeQGIS-<version>.zip` (French translation and this manual included).
2. In QGIS: *Plugins › Manage and Install Plugins › Install from ZIP*, choose that
   file, then **Install Plugin**.

Once HomeQGIS is published on plugins.qgis.org, it is also in *Plugins › Manage and
Install Plugins* (search "HomeQGIS"), and QGIS offers its updates.

## For development

1. In QGIS: *Settings › User Profiles › Open Active Profile Folder*.
2. Go to `python/plugins/` (create it if needed).
3. Copy the `homeQGIS` folder of the repository there, or better, make a
   symbolic link to it, so that every `git pull` is picked up.
4. Restart QGIS and enable **HomeQGIS** in *Plugins › Manage and Install Plugins ›
   Installed*.

!!! tip
    The **Plugin Reloader** plugin reloads the code after a change without
    restarting QGIS.

## Building the zip yourself

From the repository, with `python3`, `zip` and mkdocs (with mkdocs-material). On
Debian or Ubuntu:

```sh
sudo apt install zip python3-pyqt5 pipx
pipx install mkdocs && pipx inject mkdocs mkdocs-material mkdocs-static-i18n
```

(or mkdocs in a virtual environment, given with `make zip MKDOCS=<venv>/bin/mkdocs`).
Qt's `lrelease` (`qttools5-dev-tools`) is only needed to compile a changed
translation (`make translations`).

| Command | What it does |
|---|---|
| `make` | lists the commands, with the version |
| `make check` | the same checks as GitHub (syntax, names, translations, forms, changelog, tests) |
| `make zip` | `dist/homeQGIS-<version>.zip`: checks, French translation, user manual inside |
| `make install` | copies the plugin into a QGIS profile (`PROFILE=default`) |
| `make release` | tags `v<version>` on a committed and pushed `main` (version `X.Y.Z`) |
| `make clean` | removes what the build made |

Pushing the tag makes GitHub build the zip, the release and the upload to
plugins.qgis.org: see `PUBLISHING.md` in the repository.

## Updating

Install the new zip the same way: QGIS replaces the plugin. Your settings, room
groups and history are kept. Before a big update, a
[configuration backup](settings.md#backup) does no harm.

!!! note "From DomotiQGIS"
    The plugin was called **DomotiQGIS** (folder `valetudo_qgis`). HomeQGIS (folder `homeQGIS`) is
    installed beside it, not over it: uninstall DomotiQGIS in *Plugins › Manage and
    Install Plugins › Installed* (HomeQGIS reminds you while both are there). Your
    settings, tokens, projects, history and backups are kept. The same goes for a
    copy installed in a `homeqgis` folder (lower case) for a short while: uninstall
    it, or delete that folder. If you used the
    [app launcher](app.md), create it again: it now uses a *HomeQGIS* profile.
