# History

Every outing of the robot, from leaving its dock to coming back, is recorded as
long as QGIS runs — panel open or not.

![The History tab](../images/history.png)

## What is recorded

One GeoPackage per day, `<project folder>/history/robot_YYYY-MM-DD.gpkg` (an outing
that crosses midnight stays in the file of the day it started), with three layers:

| Layer | One feature per | Main attributes |
|---|---|---|
| `outings` | outing (line) | start, end, duration, distance, activities, `job_type`, `scheduled`, rooms, area, result, `source` |
| `segments` | continuous activity within an outing (line) | `activity`, detail (rooms, zone, spot, whole home), `job_type`, `scheduled` |
| `points` | reading, about every 2 s while moving | time, `activity`, state, battery, Wi-Fi signal, `source` |

- `activity`: `cleaning`, `go_to`, `returning`, `manual`, `mapping` or `other`.
- `job_type`: `vacuum`, `mop` or `both`.
- `scheduled`: the outing started within two minutes of one of the robot's timers,
  and not from the plugin.
- `rooms`: the rooms Valetudo was asked to clean, or, for a whole-home cleaning, the
  rooms the outing's line spent some time in (at least 3 m and 5 % of its length).
- Lines: the readings come every few seconds, so on their own they cut straight
  across the room. When an outing ends, the outing and its segments take the
  precise line of Valetudo's own path of the job, cut where the activity changed.
  The points stay the readings themselves. Outings recorded before this change
  keep their straight lines.
- Time on the dock is not recorded.

!!! note "Save the project first"
    The history folder sits next to the project. Until the project is saved (see
    [the robot project](../first-steps.md#the-robot-project)), the outing under way
    is kept in memory and a message offers to save the project.

Turn it off in the settings: tab *Robot*, *History*.

## The History tab

The outings of a **day**, a **week**, a **month** or a **year** (◀ ▶, *Today*):
start (with an alarm clock when a schedule started it), duration, activities, job, rooms, how it
ended, and the totals. A week or a month is grouped by day; a year by month, folded,
with the date in front of each outing.

- **Selecting** an outing already on the map selects it there and zooms to it.
- **Load on map** (or a double-click) adds the day, or the whole week, month or
  year (only the selected outing's day in a month or a year), under
  *HomeQGIS › History › Week NN · YYYY › day*: segments coloured by activity over a light
  halo of each outing, and the points, hidden at first.
- **Replay** plays the selected outing (or the day) in QGIS's **Temporal
  Controller**: the robot goes from one recorded position to the next, and its path is
  drawn behind it, coloured by activity. Times when nothing was recorded are skipped,
  and no line crosses a hole in the recording. Next to it, the speed: *Fast (30 s)*,
  *Normal (1 min)* or *Point by point* (each position, 10 per second). The robot and
  its path are temporary layers (*HomeQGIS › Replay in progress*); the robot's present position
  and the days on the map are hidden meanwhile.
- **With its video**: when the camera filmed the outing, the replay switches to the
  [Camera](camera.md) tab and shows the image of the moment (one every 2 seconds or so
  of the video), in step with the map: pause and the slider work for both. Videos are
  recognised by the date and time in their name, among those of the
  [Recordings](camera.md#recordings) group; ffmpeg is needed.
- **Stop the replay** (shown during a replay, also under its video) puts the map back as it was: the layers
  shown before, no time filter, the replay's layers removed.
- **Open folder** opens the history folder.

Layers already on the map are refreshed as new readings are written.

## Outings made while QGIS was closed

- **From the robot**: when the [Wi-Fi recorder](../extras/robot-recorder.md) is
  installed on the robot, it records the robot's position and state whenever it
  moves. Each time the plugin connects (or with **From the robot**), the outings
  QGIS did not see are added (`source` = `robot`). Those already recorded are skipped,
  and the times are corrected when the robot's clock is off. These outings have no
  job type, rooms or result: the recorder only sees the robot move.
- **From Valetudo's path**: when QGIS starts while the robot is out, or misses part
  of an outing, the outing's line is taken from Valetudo's own path of the job
  (`source` = `live+path`).
