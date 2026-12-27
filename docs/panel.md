# The panel

The panel holds everything; the QGIS menu and toolbar stay minimal.

```
┌──────────────────────────────────────────────────────────────────────────┐
│ (Wi-Fi)(logo) [Cleaning] 82 % 12 min ⚠ [cam][map] │ (Pi)● (HA)● … [⚙][⋮] │  status strip
├───────────────┬───────────────┬──────────────────────────────────────────┤
│ Robot         │ Home          │ Servers                                  │  sections
├──┬────────────┴───────────────┴──────────────────────────────────────────┤
│  │ Clean        rooms, groups, cleaning profile                          │  the robot's
│  │ Schedule     week view and list                                       │  side tabs
│  │ History      outings by day, week, month or year                      │
│  │ Camera                                                                │
│  │ Wi-Fi        signal, surveys, maps                                    │
│  │ Maintenance  robot, consumables, dock, statistics, events             │
├──┴───────────────────────────────────────────────────────────────────────┤
│ [ Start cleaning all rooms ]  [Return to dock]                           │  big button
└──────────────────────────────────────────────────────────────────────────┘
```

![The panel](images/panel.png)

The panel can be made narrow (about 300 pixels): the status strip and the rows of buttons
then go on to the next line.

## The status strip

Always visible, at the top:

- **Online or offline**, first: green Wi-Fi waves while online, struck out in red
  while [offline](#stay-offline). Click it to switch.
- **The robot**: its logo, its state as a coloured label (*Cleaning*, *Docked*,
  *Returning*…), the battery (charging or not: in its
  tooltip), and while it works the time and area of the job. On
  its dock, the label says what is going on there: a dock task first (*Docked ·
  Washing mops*, *Drying*, *Emptying*), else the charge (*Docked · Charging*,
  *Charged*). The status card over the map says the same.
- **A long job in progress**: its name and a small bar, a percentage when the job
  says how far it is (the boot watch, by stage) or a busy bar otherwise (a Valetudo
  update, the Pi's Wi-Fi map, the Wi-Fi recorder on the robot, reading the robot's
  recorder for the history); *+1* when there are more, all of them in the tooltip.
  Click it for the tab of the job.
- **⚠** when something needs you: a dock tank empty or full, a worn consumable, a
  robot error, a server with a wrong clock, Home Assistant devices unavailable or
  with a battery to change; or a warning or error not seen yet. Hover it for the
  problems; click it for the [problems and recent messages](#recent-messages).
- **The camera** opens the Camera tab; **Show on map** shows the robot on the map (see
  [On the map](map.md)).
- **The servers** you ticked *Show in the status strip* for, in the order of the
  settings: their logo and *On the air* (green), *Off the air* (red),
  *Connecting…* (grey), *No token* (orange, Home Assistant without an access
  token) or *Offline* (grey, [Stay offline](#stay-offline)). The settings can show a
  coloured dot instead. Hover one for the details.
- **⚙** opens the settings; **⋮** holds the occasional commands: *Locate*, *Watch
  robot boot*, *Reboot robot (SSH)…*, *Stay offline*, *Settings…*, *Recent
  messages…*, *Refresh now*,
  *Compact mode*, *Advanced tools*, *User manual*, *About…*.

The robot's Wi-Fi signal is in the strip's tooltip. **Click the strip** to open
the Status tab (Servers section).

## The sections

At the top of the panel, three sections:

| Section | What is in it |
|---|---|
| **Robot** | The robot's side tabs: [Clean](robot/clean.md), [Schedule](robot/schedule.md), [History](robot/history.md), [Camera](robot/camera.md), [Wi-Fi](robot/wifi.md), [Robot settings](robot/robot-settings.md), [Maintenance](robot/maintenance.md). |
| **Home** | [Home Assistant's devices](home.md), their graphs. |
| **Servers** | [A frame per server](servers.md), and the Terminal when a console or log is open. |

A section, like a side tab, gets an **orange dot** when one of the ⚠ problems
belongs to it. A section or a tab with nothing to show yet says why, with a button
to change it: *No robot yet* (**Setup assistant…**), *No server yet*, no Home
Assistant server or access token (**Settings…**), no scheduled cleaning
(**New…**), a project never saved for the history (**Save the project…**), the
outings or the jobs' videos not recorded (**Settings…**). Each tab's page starts with its title, which stays in place while
the page scrolls. The order of the robot's side tabs is set in the settings
([UI configuration](settings.md#ui-configuration)).

## The big button

At the bottom, after the robot's state: **Start cleaning all rooms** when docked
or idle, **Pause** while it works, **Resume** when paused, and **Return to dock**
next to it while the robot is away from its dock (after a *Go to*, for example). It
is also in the status line (⌂, next to the camera, while the robot is out) and can
be added to the toolbar (settings, *UI configuration*). The trip home is always
filmed: the camera records until the robot is on its dock, even with automatic
recording off.

## Compact mode

*⋮ › Compact mode* keeps only the strip and the big button. Click the strip to
unfold or fold the rest. The panel never folds by itself.

## Advanced tools

*⋮ › Advanced tools* shows the tools a first look does without: the consoles and
logs in QGIS, the Wi-Fi recorder on the robot, the boot watch and the editing of
no-go zones. Off on a new installation.

## Recent messages

Click the **⚠** (or *Recent messages…* in the ⋮ menu) for one list:

- **Now**: the problems at the moment;
- **Recent messages**: the last 20 of the session, newest first, with their time:
  what HomeQGIS showed in QGIS's message bar (commands sent, errors, warnings) and
  the problems as they came. The same message again shows once, with its count.

Click a line to open the tab where its subject is seen (Maintenance for the dock,
Status for a server…). *Clear the list* empties it. Opening the list marks the
warnings and errors as seen: the ⚠ then stays only while a problem remains.

## From QGIS's search bar

Without opening the panel: click QGIS's search bar (bottom left, or **Ctrl+K**) and
type a few letters of what you want, then **Enter**:

- a command: `dock`, `wash mops`, `clean everything`, `offline`, `locate`… (only those
  available now; a switch says whether it is on);
- a room or a [room group](robot/clean.md) to clean: `kitchen`, `living`… (with the
  number of passes chosen in the Clean tab), or a
  [favourite cleaning](robot/clean.md#favourite-cleanings) by its name;
- a tab of the panel to open: `camera`, `history`, `maintenance`…

Words can be in any order, partial, without accents; the names are those of QGIS's
language, and the commands are also found by their English words. Start with
**`hqg `** (and a space) to see only HomeQGIS's answers.

## Stay offline

Away from home, the robot, Home Assistant and the servers cannot be reached: without
this, HomeQGIS keeps trying (and says *Robot unreachable*). **Stay offline** (in the
toolbar, the plugin's menu and *⋮*) stops every connection:

- the robot: no live map, camera, history recording, Wi-Fi recorder check or SSH;
  its commands are greyed out, and the strip says **Offline**;
- Home Assistant: the Home section keeps the devices last read (and says when),
  the sensors on the map keep their last values;
- the servers: their frames say *Offline*; no web, SSH, remote desktop or
  Wake-on-LAN button, no console or log; no Wi-Fi map from the Pi.

What is kept in the project still works: the map layers, the History tab, the days
since cleaned and trouble spots, the obstacle diary, the recordings, the map
snapshots, the settings and this manual.

QGIS starts offline: untick it to connect. To start online instead, untick
*Start offline* in the [settings](settings.md#ui-configuration); QGIS then starts
as the last session ended. The setup assistant connects when it finishes. The parts still reached while offline (for instance Home
Assistant, if you reach it from outside) are chosen in the
[settings](settings.md#ui-configuration).

## How often it refreshes

While the panel is visible: the robot every 5 s while it works and every 30 s
otherwise; Linux computers and Pis every 30 s; Home Assistant every minute; Kodi
every 5 s; the Home section every 15 s while it is shown. *⋮ › Refresh now* and
the Status tab's **Refresh all** read everything again at once.

Some things run even when the panel is closed: the robot's
[history](robot/history.md) and the [dock notifications](robot/maintenance.md#dock-station-notifications).
