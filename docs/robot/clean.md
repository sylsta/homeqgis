# Clean

![The Clean tab](../images/clean.png)

## Rooms and room groups

Rooms are a checkable tree: **All rooms**, then your own **room groups**. Ticking
a group ticks its rooms (partly ticked when only some are). A room in several
groups is the same room: ticked everywhere, cleaned once.

Room groups are written in `valetudo_room_groups.ini`, in the QGIS profile folder.
Right-click in the tree, or *Edit room groups…* in the settings, opens it:

```ini
# one [Group] per section, one room per line (as named on the robot,
# case does not matter), or #<id>
[Water]
Kitchen
Bathroom

[Living]
Living room
Dining room
```

The panel reloads it as soon as it is saved. Names the robot does not know are
greyed out (*not found on the robot*).

## Favourite cleanings

Cleanings you run often, in one click: their buttons are above the rooms.

- **Make one**: tick the rooms, choose the passes and the cleaning profile (fan speed,
  water, mode), then **Save as favourite…** (the star with a +) and give it a name.
- **Run it**: click its button. HomeQGIS sets its profile on the robot (only what
  differs), then cleans its rooms with its passes. Also from
  [QGIS's search bar](../panel.md#from-qgiss-search-bar): type its name.
- **Right-click** it: *Clean now*, *Replace with the ticked rooms and current
  settings*, *Tick its rooms*, *Rename…*, *Delete*. Hover it to see what it does.

Favourites belong to the robot they were made for. A room renumbered by the robot (a
new map) is found again by its name; a room no longer on the map is left out.

## Cleaning profile

Mode (vacuum, mop or both), water usage and fan speed, as your robot offers them.
They apply at once.

## Commands

- **Clean everything** — the whole home.
- **Clean room(s)** — the ticked rooms.
- **Clean a zone…** — draw a rectangle on the map.
- **Go to…** — click a point on the map.
- **Drive by hand…** — a remote control, for robots that offer Valetudo's manual
  control (most Dreame and Roborock robots; not the Eureka/Midea J15 robots, where
  Valetudo does not offer it yet — the button is then not shown): hold the arrow keys (or W A S D, Z Q S D) or the window's buttons; the
  robot stops when you let go. The speed is set in the window. The Camera tab opens
  so that you see where it goes. Closing the window leaves the robot where it is
  (**Return to dock** sends it home).
- **Passes** (1 to 3) — for rooms and zones.

*Clean a zone…* and *Go to…* stay pressed until you have drawn the zone or clicked
the point; they need the map shown first.

## Go to, on robots without it

Some robots (e.g. Eureka J15 Pro Ultra) have no Go to in Valetudo. The plugin then
cleans a 60 cm zone at that spot and pauses the robot as soon as it is within 50 cm.

With **Without cleaning** ticked (under the button, on by default), the plugin
first switches to the quietest settings the robot offers (vacuum only so the mops
stay up, water off, fan off or lowest), and puts yours back when the trip ends,
whatever its end. If the robot refuses a change, the trip is cancelled and nothing
is left changed. Most robots have no "fan off" in Valetudo: they still vacuum
gently on the way.

## Editing rooms

Right-click a room, in the tree or on the map (with *Pick rooms on the map*):

- **Rename…**
- **Join with ▸** another room.
- **Split with a line on the map…** — click the two ends of the cut line, from wall
  to wall (right-click or Esc cancels).

Each edit asks for a confirmation; the room list and the map are then reloaded. If
the robot refuses (e.g. a line that does not cross the room), its message is shown.
