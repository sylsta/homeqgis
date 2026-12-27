# Contributing to HomeQGIS

## Working from the sources

1. In QGIS: *Settings › User Profiles › Open Active Profile Folder*.
2. Go to `python/plugins/` (create it if needed).
3. Symlink the `homeQGIS` folder of this repository there, so that every change is
   picked up (or `make install PROFILE=<profile>` to copy it).
4. Restart QGIS and enable HomeQGIS in *Plugins › Manage and Install Plugins ›
   Installed*.

Tip: the **Plugin Reloader** plugin reloads the code after each change without
restarting QGIS.

New features go to the `dev` branch, fixes to `main` (then merged into `dev`): see
[PUBLISHING.md](PUBLISHING.md).

## Tools

```sh
pip install -r requirements/development.txt   # pre-commit, pytest, mkdocs
pre-commit install                            # the style hooks on each commit
make check                                    # the same checks as the CI
```

`make` lists every command: `check`, `translations`, `changelog`, `zip`, `install`,
`release`, `clean`. Qt's `lrelease` (Debian/Ubuntu: `qttools5-dev-tools`) compiles the
translations; PyQt5 (`python3-pyqt5`) lets `make check` load the forms.

Checks (`make check`, also run by the CI on every push):

- `scripts/check_names.py`: undefined names (e.g. a missing import);
- `scripts/check_translations.py`: every string of the code and forms translated;
- `scripts/changelog_to_metadata.py --check`: metadata.txt's changelog is CHANGELOG.md's;
- `scripts/check_ui.py`: every form loads and has the objects the code uses;
- `tests/unit` (pytest): tests that need no QGIS; `tests/qgis` run where QGIS is
  installed (`python3 -m pytest tests`), and in the CI (job `qgis`).

## Code layout

The plugin follows the layout of the
[Oslandia QGIS plugin template](https://oslandia.gitlab.io/qgis/template-qgis-plugin/):
`plugin_main.py`, `__about__.py`, `gui/`, `toolbelt/`, `resources/`, then one
subpackage per feature.

| Path | Role |
|------|------|
| `__init__.py`, `plugin_main.py` | Entry point (`classFactory`); toolbar, menu, wiring between client, layers and panel |
| `__about__.py`, `metadata.txt` | The plugin's identity (name, version, links), read from metadata.txt |
| **`gui/`** | **Dialogs and forms** |
| `dlg_settings.py` + `dlg_settings.ui` | The page in *Settings › Options* |
| `dlg_setup_wizard.py`, `dlg_about.py` | First-start assistant; About page |
| `locator_filter.py` | HomeQGIS in QGIS's search bar (commands, rooms, tabs) |
| `status_panel.ui`, `timer_dialog.ui` | The panel's form; the timer editor's form |
| **`toolbelt/`** | **Shared plumbing** |
| `settings.py` | Setting keys and `load_settings()` |
| `i18n.py`, `icons.py`, `ui_loader.py`, `paths.py` | `tr()`, icons, forms of `gui/`, the plugin's folder |
| `online.py` | *Stay offline*: the switch and the parts still reached |
| `coords.py` | Frame conversion (the only place that flips the Y axis); the robot's CRS in cm |
| `project_layers.py` | Our layers found again in a project, saved next to it |
| `layer_tree.py` | The HomeQGIS group of the layer tree, its sub-groups; projects of earlier versions tidied |
| `messages.py`, `jobs.py` | Recent messages (the strip's ⚠); long jobs in progress (the strip's bar) |
| `config_backup.py`, `manual.py` | Configuration backup (JSON); the user manual |
| **`resources/`** | `images/` (icons), `i18n/` (`homeqgis_fr.ts` and its `.qm`), `help/` (the manual, built) |
| **`valetudo/`** | **The robot's API and what is built on it** |
| `client.py`, `sse.py` | Asynchronous calls to the Valetudo API; live state and map (server-sent events) |
| `robot_settings.py`, `box.py`, `boot_monitor.py` | Robot settings tab; Valetudo itself (Maintenance); boot timing |
| `goto_emulation.py`, `quiet_travel.py`, `drive_dialog.py` | "Go here" without the capability, quiet go-to, driving by hand |
| `schedule.py`, `schedule_view.py`, `timer_dialog.py` | Scheduled cleanings: timers, week view, editor |
| **`map/`** | **The robot's map in QGIS** |
| `layers.py`, `overlay.py`, `tools.py` | Map JSON → layers; status card over the canvas; zone / go-to / room tools |
| `restrictions.py`, `rooms_tree.py`, `room_groups.py` | No-go zones and virtual walls; rooms tree and room groups |
| `admin.py`, `changes.py` | Map snapshots, pending map, mapping pass, reset; map changes and walls |
| `views.py` | Ready-made map views (Live, Cleaning…), kept as QGIS map themes |
| `floor_insights.py`, `insight_styles.py`, `obstacle_diary.py` | Days since cleaned, trouble spots, the obstacle diary |
| **`camera/`** | `stream.py`, `widget.py`, `recorder.py`, `views.py`, `recordings.py`: H.264 with ffmpeg, video widget, MP4 recording, frames on the map, recordings browser |
| **`history/`** | `logic.py`, `store.py`, `recorder.py`, `tab.py`: outings computed, stored per day, recorded, browsed |
| **`wifi/`** | `survey.py`, `robot_survey.py` (+ `valetudo_wifi_survey.sh`, run on the robot), `pi_maps.py`: Wi-Fi maps |
| **`home/`** | `ha_client.py`, `ha_home.py`, `ha_history.py` (no Qt), `ha_block.py`, `tab.py`, `detail.py`, `sensors.py`: Home Assistant |
| **`servers/`** | `model.py`, `editor.py`, `frames.py`, `host_info.py`, `ssh_*.py`, `console_tab.py`, `log_tab.py`, `log_tail.py`, `system_terminal.py`, `remote_desktop.py`, `wol.py`, `kodi_*.py`: the servers |
| **`panel/`** | `status_panel.py` (`ValetudoPanel`) and its mixins, one per tab (`clean_tab.py`, `schedule_tab.py`, `wifi_tab.py`, `camera_tab.py`, `terminal_tab.py`, `servers_section.py`, `robot_state.py`); `common.py`, `widgets.py` (with the strip's job bar and the empty tabs' notes), `charts.py` |
| **`launcher/`** | `app.py`, `dialog.py`: HomeQGIS as an app (its own QGIS profile) |

Outside the plugin: `docs/` (the manual, MkDocs), `tests/`, `scripts/` (checks,
changelog, upload), `requirements/`, `pi/` (scripts for the Raspberry Pi).

## Screenshots of the manual

`make screenshots`, then `make screenshots-docs`: they are taken by a script, in QGIS, with
an invented home. See [docs/images/SCREENSHOTS.md](docs/images/SCREENSHOTS.md).

## Forms

The settings page, the panel and the timer editor are laid out in Qt Designer files
(`homeQGIS/gui/*.ui`); open them with Qt Designer, or *QGIS Designer* (shipped with
QGIS, it knows the QGIS widgets). The Python code fills them at run time and wires
them. Never remove or replace an existing layout without agreeing on it first.

- Keep the object names: each module lists the ones it uses in `UI_WIDGETS`, and
  loading fails with a clear message if one is missing.
- Leave the form's *class* (`<class>` in the file) as `ValetudoQgis`: it is the
  translation context, shared with `tr()`.
- Mark texts that must not be translated (units, examples, `—`) as not translatable.

## Translations

- Every user-facing string is written in English and wrapped in `tr("...")` (from
  `homeQGIS/toolbelt/i18n.py`) with a string literal, or typed in a form. Use named
  placeholders and `.format()`: `tr("Command “{command}” sent.").format(command=...)`.
- Translate each new string by hand in `homeQGIS/resources/i18n/homeqgis_fr.ts`
  (or with Qt Linguist), then `make translations` and commit the `.ts` **and** the
  `.qm`. The CI fails when a committed `.qm` is not compiled from its `.ts`; its
  `translations-qm` artifact holds the right one.
- To add a language: copy the `.ts` to `homeqgis_<lang>.ts`, set its `language`
  attribute, translate it, compile it.

## User manual

The Markdown files of `docs/` (MkDocs, Material theme), published by Read the Docs
(`.readthedocs.yaml`) and copied into the plugin's zip. Every change visible to the
user updates its page in the same commit, in every language of the manual.

The manual is in English (`page.md`) and French (`page.fr.md`, next to it). Inside
the plugin, mkdocs-static-i18n builds both in one site (the French under `fr/`), and
the plugin opens the French one when QGIS runs in French (`toolbelt/manual.py`). On
Read the Docs, each language is a project of its own (PUBLISHING.md), built by
`scripts/rtd_config.py`. A page with no `.fr.md` falls back to
English. Titles of the French pages keep the English anchor, e.g.
`## Serveurs {#servers}`, so that links such as `settings.md#servers` work in both
languages; navigation titles are translated in `mkdocs.yml` (`nav_translations`).
To add a language: a `languages` entry in `mkdocs.yml`, `page.<lang>.md` files, its
code in `MANUAL_LANGUAGES` (`manual.py`) and in the CI's loop, and a Read the Docs
project in that language, added as a translation. To preview:

```sh
mkdocs serve        # then open http://127.0.0.1:8000
```

Screenshots are placeholders until taken: `docs/images/SCREENSHOTS.md` lists them.

## Commits

One coherent change per commit, with a clear English message; the code is commented
in English. Add the change to CHANGELOG.md (`[Unreleased]`) when users will see it.
