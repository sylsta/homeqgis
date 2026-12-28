# Changelog

All notable changes to HomeQGIS, one short line each. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the versions
[Semantic Versioning](https://semver.org/) (X.Y.Z: Y for new features, Z for fixes).

Before a release, `make changelog` copies this file into `homeQGIS/metadata.txt`
(see PUBLISHING.md).

## [Unreleased]

- Fixed: every command ticked for the toolbar is shown in it, not only while *Show on map* is on

## [0.6.1] - 2026-12-27

- Manual: real screenshots, and one address for all its languages
- Fixed: the battery's text was cut in the panel's strip
- Fixed: *Home* list without the names of the devices in a narrow panel
- Fixed: empty squares on computers without an emoji font (icons instead)
- Fixed: empty tick boxes and help texts could not be seen in a dark theme
- Fixed: *Maintenance* scrolled sideways in a narrow panel (buttons of the dock station)

## [0.6.0] - 2026-12-26

- Replay: the robot moves from position to position and draws its path; choice of speed
- Replay: the video of the outing, if it was filmed, in step with the map
- *Stop the replay*: puts the map back as it was before the replay
- Home replay: the robot moves through the rooms
- The panel can be made much narrower: its rows of buttons go on to the next line
- Fixed: the home replay was off by the time zone
- Replaying one outing no longer shows the day's earlier ones

## [0.5.0] - 2026-12-22

- QGIS starts offline by default (setting *Start offline*)
- The robot project is no longer opened when QGIS starts, unless you ask for it in the settings

## [0.4.5] - 2026-12-21

- Uploaded to plugins.qgis.org with every security rule applied (none skipped)

## [0.4.4] - 2026-12-21

- Passes the security scan of plugins.qgis.org (0.4.3 was blocked by Bandit warnings)

## [0.4.3] - 2026-12-20

- Author shown by its full name, Sylvain Théry

## [0.4.2] - 2026-12-20

- Passes the security scan of plugins.qgis.org (0.4.1 was blocked by false alarms)
- The macOS app launcher is executable by its owner only

## [0.4.1] - 2026-12-20

- Plugin package: the licence file inside it, as plugins.qgis.org requires

## [0.4.0] - 2026-12-20

- Map views (Live, Cleaning, History, Wi-Fi, Home), also kept as QGIS map themes
- All the plugin's layers in one HomeQGIS group, a group per part; older projects tidied
- Panel: long jobs in progress shown in the strip, with a bar
- Panel: an empty tab says why, with a button to change it
- User manual in French, opened in French when QGIS runs in French
- Stay offline: one switch (toolbar, menu, panel strip) that stops every connection
- Settings: the parts still reached while offline (robot, Home Assistant, servers)
- Online/offline icon first in the panel's strip
- Settings: the toolbar's commands to tick and reorder
- Settings: the robot's tabs to tick (show or hide) and reorder, beside the toolbar
- Panel: a Robot settings tab, apart from Maintenance, grouped by theme
- QGIS's search bar (Ctrl+K): commands, rooms to clean and panel tabs
- Favourite cleanings: rooms, passes and profile run in one click (Clean tab, search bar)
- Recent messages: the ⚠ lists the problems and the session's last 20 messages
- Settings: a search box that opens the tab of a setting and marks it
- User manual on Read the Docs
- Licence: GPL 3 or later

## [0.3.1] - 2026-11-24

- Renamed HomeQGIS (formerly DomotiQGIS)
- Side-tab panel with a Status tab (robot, Raspberry Pi, Home Assistant, NUC, Kodi)
- Home Assistant, NUC and Kodi
- SSH consoles and logs (robot, Pi, Home Assistant, NUC)
- Schedule week view
- Wi-Fi survey on the robot and maps on the Pi
- Camera recording
- Encrypted tokens and passwords
- Configuration backups and reset
- About page

## [0.2.0]

- Internationalisation: English source strings, French translation

## [0.1.0]

- First version
