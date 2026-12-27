"""The invented home of the manual's screenshots: its floor plan, and its servers.

Used by screenshots.py, which runs the servers, and by screenshots_qgis.py, which draws
its history (inside QGIS). Only the standard library, no QGIS.

The robot (Valetudo), Home Assistant and Kodi are played by one small web server on this
computer. QGIS reaches it as its *proxy*: the plugin asks for http://192.168.1.20/…, as in
a real home, and gets the answer from here. Nothing asked by this QGIS leaves the
computer: an address that is not in the invented home is refused, even if a machine of
your network has it.
"""

import json
import math
import re
import threading
import time
from collections import deque
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlsplit

ROBOT, HOME_ASSISTANT, KODI = "192.168.1.20", "homeassistant.local", "192.168.1.42"
RASPBERRY, NUC = "192.168.1.30", "192.168.1.40"

# -- the floor plan, in pixels of 5 cm as Valetudo draws it --------------------------------

PIXEL_CM = 5
ORIGIN = 100   # pixels, on both axes
# id -> (French name, English name, x1, y1, x2, y2)
ROOMS = {
    "16": ("Séjour", "Living room", 0, 0, 110, 84),
    "17": ("Cuisine", "Kitchen", 112, 0, 200, 62),
    "18": ("Entrée", "Hall", 112, 64, 200, 84),
    "19": ("Chambre", "Bedroom", 0, 86, 78, 160),
    "20": ("Bureau", "Office", 80, 86, 138, 160),
    "21": ("Salle de bain", "Bathroom", 140, 86, 200, 160),
}
DOORS = ((110, 66, 112, 80, "16"), (150, 62, 164, 64, "17"), (118, 84, 130, 86, "20"),
         (152, 84, 164, 86, "21"), (40, 84, 54, 86, "19"))
FURNITURE = ((6, 8, 24, 52), (56, 26, 82, 44), (112, 0, 200, 11), (140, 30, 170, 42),
             (20, 112, 58, 160), (80, 142, 118, 160), (178, 86, 200, 128), (0, 86, 12, 104))
DOCK = (194, 74)
OBSTACLES = ((98, 60, "Shoe (87%)"), (34, 98, "Sock (74%)"), (122, 56, "Cable (69%)"))


def floor():
    """{(x, y): room id} of the pixels the robot can reach."""
    pixels = {}
    for room, (_fr, _en, x1, y1, x2, y2) in ROOMS.items():
        pixels.update({(x, y): room for x in range(x1, x2) for y in range(y1, y2)})
    for x1, y1, x2, y2, room in DOORS:
        pixels.update({(x, y): room for x in range(x1, x2) for y in range(y1, y2)})
    for x1, y1, x2, y2 in FURNITURE:
        for x in range(x1, x2):
            for y in range(y1, y2):
                pixels.pop((x, y), None)
    return pixels


FLOOR = floor()
WALLS = {(x + dx, y + dy) for x, y in FLOOR for dx in (-1, 0, 1) for dy in (-1, 0, 1)
         if (x + dx, y + dy) not in FLOOR}
MARGIN = 3   # pixels: the robot's centre keeps this far from the walls
REACH = {(x, y) for x, y in FLOOR
         if all((x + dx, y + dy) in FLOOR for dx in (-MARGIN, 0, MARGIN)
                for dy in (-MARGIN, 0, MARGIN))}


def centimetres(pixel):
    """A pixel in Valetudo's coordinates (cm, y downwards)."""
    return round((pixel[0] + ORIGIN) * PIXEL_CM), round((pixel[1] + ORIGIN) * PIXEL_CM)


def straight(a, b):
    """Whether the robot can go straight from a to b."""
    steps = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
    return all((round(a[0] + (b[0] - a[0]) * i / steps),
                round(a[1] + (b[1] - a[1]) * i / steps)) in REACH for i in range(steps + 1))


def way(a, b):
    """The corners of the shortest way from a (left out) to b, around the walls."""
    if straight(a, b):
        return [b]
    came, queue = {a: None}, deque([a])
    while queue and b not in came:
        x, y = queue.popleft()
        for step in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if step in REACH and step not in came:
                came[step] = (x, y)
                queue.append(step)
    if b not in came:
        return [b]
    full, here = [], b
    while here is not None:
        full.append(here)
        here = came[here]
    full.reverse()
    corners, at = [], 0
    while at < len(full) - 1:   # as far as one can see, each time
        at = next(i for i in range(len(full) - 1, at, -1)
                  if i == at + 1 or straight(full[at], full[i]))
        corners.append(full[at])
    return corners


def sweep(room, gap=6):
    """The ends of the parallel lines that clean a room."""
    _fr, _en, x1, y1, x2, y2 = ROOMS[room]
    left, lines = {}, []
    for y in range(y1 + MARGIN, y2 - MARGIN + 1, gap):
        runs, start = [], None
        for x in range(x1, x2 + 1):
            inside = x < x2 and (x, y) in REACH and FLOOR.get((x, y)) == room
            if inside and start is None:
                start = x
            elif not inside and start is not None:
                runs.append((start, x - 1))
                start = None
        left[y] = [run for run in runs if run[1] - run[0] > 4]
    while any(left.values()):   # one side of the furniture, then the other
        previous = None
        for y in sorted(left):
            fits = [r for r in left[y] if previous is None
                    or (r[0] <= previous[1] and r[1] >= previous[0])]
            if not fits:
                if previous is not None and left[y]:
                    break
                continue
            run = max(fits, key=lambda r: r[1] - r[0])
            left[y].remove(run)
            previous = run
            forward = len(lines) % 2 == 0
            lines.append(((run[0], y), (run[1], y)) if forward else ((run[1], y), (run[0], y)))
    return [end for line in lines for end in line]


def journey(rooms, back=True):
    """The robot's way (pixels): from the dock, through these rooms, and back."""
    points = [(DOCK[0] - 4, DOCK[1])]
    for room in rooms:
        for target in sweep(room):
            points += way(points[-1], target)
    if back:
        points += way(points[-1], points[0])
    return points


def sampled(points, step):
    """The same way with a point every step pixels, as the robot is recorded."""
    out = [points[0]]
    for a, b in zip(points, points[1:]):
        length = math.hypot(b[0] - a[0], b[1] - a[1])
        parts = max(1, round(length / step))
        out += [(a[0] + (b[0] - a[0]) * i / parts, a[1] + (b[1] - a[1]) * i / parts)
                for i in range(1, parts + 1)]
    return out


def room_name(room, lang):
    return ROOMS[room][0 if lang == "fr" else 1]


# -- Home Assistant's devices -----------------------------------------------------------------
# (room, name fr, name en, maker, model, integration, [entity…]); an entity:
# (id, suffix fr, suffix en, unit, device class, kind, base, swing)
def _climate(key, base, battery):
    return [(f"sensor.{key}_temperature", "température", "temperature", "°C", "temperature",
             "wave", base, 1.6),
            (f"sensor.{key}_humidity", "humidité", "humidity", "%", "humidity", "wave", 52, -6),
            (f"sensor.{key}_battery", "pile", "battery", "%", "battery", "battery", battery, 0.4),
            (f"sensor.{key}_linkquality", "liaison", "link quality", "lqi", None, "wave", 142, 18)]


DEVICES = (
    ("16", "Thermomètre séjour", "Living room thermometer", "Aqara", "WSDCGQ11LM", "zha",
     _climate("living_room", 20.6, 87)),
    ("16", "Lampe du séjour", "Living room lamp", "IKEA", "TRÅDFRI", "zha",
     [("light.living_room", "", "", None, None, "evening", 0, 0)]),
    ("16", "Porte-fenêtre", "Patio door", "Aqara", "MCCGQ11LM", "zha",
     [("binary_sensor.patio_door", "", "", None, "door", "visits", 5, 0),
      ("sensor.patio_door_battery", "pile", "battery", "%", "battery", "battery", 64, 0.3)]),
    ("17", "Thermomètre cuisine", "Kitchen thermometer", "Aqara", "WSDCGQ11LM", "zha",
     _climate("kitchen", 21.4, 78)),
    ("17", "Prise du lave-vaisselle", "Dishwasher plug", "Shelly", "Plug S", "shelly",
     [("sensor.dishwasher_power", "puissance", "power", "W", "power", "cycles", 0, 1900)]),
    ("18", "Porte d'entrée", "Front door", "Aqara", "MCCGQ11LM", "zha",
     [("binary_sensor.front_door", "", "", None, "door", "visits", 8, 0),
      ("sensor.front_door_battery", "pile", "battery", "%", "battery", "battery", 71, 0.3)]),
    ("18", "Détecteur entrée", "Hall motion sensor", "Philips", "SML001", "hue",
     [("binary_sensor.hall_motion", "", "", None, "motion", "visits", 14, 0)]),
    ("19", "Thermomètre chambre", "Bedroom thermometer", "Aqara", "WSDCGQ11LM", "zha",
     _climate("bedroom", 18.7, 92)),
    ("20", "Thermomètre bureau", "Office thermometer", "Aqara", "WSDCGQ11LM", "zha",
     _climate("office", 19.8, 55)),
    ("21", "Thermomètre salle de bain", "Bathroom thermometer", "Aqara", "WSDCGQ11LM", "zha",
     _climate("bathroom", 21.9, 81)),
)
#: The sensors placed on the map: entity -> pixel.
PLACED = {"sensor.living_room_temperature": (100, 20), "sensor.kitchen_temperature": (184, 20),
          "sensor.bedroom_temperature": (68, 150), "sensor.office_temperature": (128, 134)}


def entity_state(entity, t):
    """The state of an entity at a time: always the same for the same time."""
    key, _fr, _en, _unit, _class, kind, base, swing = entity
    seed = sum(map(ord, key)) % 97
    local = datetime.fromtimestamp(t)
    hour = local.hour + local.minute / 60
    if kind == "wave":   # warmest at 5 pm, small moves
        value = base + swing * math.cos((hour - 17) / 24 * 2 * math.pi) \
            + abs(swing) * 0.18 * math.sin(t / 2900 + seed) + abs(swing) * 0.1 * math.sin(
                t / 1130 + seed)
        return f"{value:.0f}" if abs(base) > 60 else f"{value:.1f}"
    if kind == "battery":
        return f"{base + swing * (time.time() - t) / 86400:.0f}"
    if kind == "evening":
        return "on" if 18 <= hour < 23.2 or 7 <= hour < 8 else "off"
    if kind == "cycles":   # the dishwasher, after the meals
        return f"{swing if (hour - 13.5) % 7.5 < 0.4 else 60 if (hour - 13.5) % 7.5 < 1.5 else 0:g}"
    # visits: open, or somebody there, a few minutes at some hours of the day
    slot = int(t // 420)
    return "on" if 7 <= hour < 22 and (slot * 7919 + seed * 31) % 97 < base else "off"


def entities():
    return {e[0]: (device, e) for device in DEVICES for e in device[6]}


def entity_name(device, entity, lang):
    name, suffix = (device[1], entity[1]) if lang == "fr" else (device[2], entity[2])
    return f"{name} {suffix}".strip()


# -- the servers ----------------------------------------------------------------------------------

class InventedHome:
    """What the servers answer."""

    def __init__(self, lang):
        self.lang = lang
        self.cleaning = False
        self.version = 0            # raised by each change: sent to the open streams
        self.started = time.time()

    def set_cleaning(self, cleaning):
        self.cleaning = cleaning
        self.version += 1

    # -- Valetudo -------------------------------------------------------------------------------

    def attributes(self):
        busy = self.cleaning

        def one(kind, **values):
            return {"__class": kind, "metaData": {}, **values}
        return [
            one("StatusStateAttribute", value="cleaning" if busy else "docked",
                flag="segment" if busy else "none"),
            one("BatteryStateAttribute", level=76 if busy else 100,
                flag="discharging" if busy else "charged"),
            one("PresetSelectionStateAttribute", type="fan_speed", value="medium"),
            one("PresetSelectionStateAttribute", type="water_grade", value="medium"),
            one("PresetSelectionStateAttribute", type="operation_mode", value="vacuum_and_mop"),
            one("AttachmentStateAttribute", type="dustbin", attached=True),
            one("AttachmentStateAttribute", type="watertank", attached=True),
            one("AttachmentStateAttribute", type="mop", attached=True),
            one("DockStatusStateAttribute", value="idle"),
            one("DockComponentStateAttribute", type="water_tank_clean", value="ok"),
            one("DockComponentStateAttribute", type="water_tank_dirty", value="ok"),
            one("DockComponentStateAttribute", type="detergent", value="ok"),
            one("DockComponentStateAttribute", type="dustbag", value="ok"),
        ]

    def map(self):
        def runs(pixels):
            """Valetudo's compressedPixels: x, y, length of each horizontal run."""
            out = []
            for x, y in sorted(pixels, key=lambda p: (p[1], p[0])):
                if out and out[-2] == y + ORIGIN and out[-3] + out[-1] == x + ORIGIN:
                    out[-1] += 1
                else:
                    out += [x + ORIGIN, y + ORIGIN, 1]
            return out

        def entity(kind, pixels, **meta):
            return {"__class": "PointMapEntity", "type": kind, "metaData": meta,
                    "points": [c for pixel in pixels for c in centimetres(pixel)]}
        layers = [{"__class": "MapLayer", "type": "wall", "metaData": {},
                   "compressedPixels": runs(WALLS)}]
        for room in ROOMS:
            pixels = [p for p, r in FLOOR.items() if r == room]
            layers.append({"__class": "MapLayer", "type": "segment",
                           "metaData": {"segmentId": room, "name": room_name(room, self.lang),
                                        "active": self.cleaning and room in ("16", "17"),
                                        "area": len(pixels) * PIXEL_CM ** 2},
                           "compressedPixels": runs(pixels)})
        found = [entity("charger_location", [DOCK], angle=270),
                 entity("no_go_area", [(0, 0), (30, 0), (30, 6), (0, 6)]),
                 entity("no_mop_area", [(28, 58), (62, 58), (62, 80), (28, 80)]),
                 entity("virtual_wall", [(14, 105), (30, 105)])]
        found += [entity("obstacle", [(x, y)], label=label, id=str(n))
                  for n, (x, y, label) in enumerate(OBSTACLES)]
        if self.cleaning:
            path = journey(["17", "16"], back=False)
            path = path[:-13]   # not finished
            (ax, ay), (bx, by) = path[-2:]
            angle = round(math.degrees(math.atan2(bx - ax, ay - by))) % 360
            found += [entity("path", path), entity("robot_position", path[-1:], angle=angle)]
        else:
            found.append(entity("robot_position", [(DOCK[0] - 3, DOCK[1])], angle=270))
        return {"__class": "ValetudoMap", "metaData": {"version": 2, "nonce": "invented"},
                "size": {"x": 5120, "y": 5120}, "pixelSize": PIXEL_CM,
                "layers": layers, "entities": found}

    CAPABILITIES = {   # capability -> what its GET says
        "BasicControlCapability": None, "ZoneCleaningCapability": None,
        "GoToLocationCapability": None, "LocateCapability": None,
        "MapSegmentEditCapability": None, "MapSegmentRenameCapability": None,
        "AutoEmptyDockManualTriggerCapability": None, "MopDockCleanManualTriggerCapability": None,
        "MopDockDryManualTriggerCapability": None, "SpeakerTestCapability": None,
        "CombinedVirtualRestrictionsCapability": {"virtualWalls": [], "restrictedZones": []},
        "FanSpeedControlCapability": ["low", "medium", "high", "max"],
        "WaterUsageControlCapability": ["low", "medium", "high"],
        "OperationModeControlCapability": ["vacuum", "mop", "vacuum_and_mop", "vacuum_then_mop"],
        "CameraLightControlCapability": {"enabled": False},
        "WifiConfigurationCapability": {"state": "connected", "details": {
            "ssid": "Maison", "signal": -54, "frequency": "2.4ghz", "ips": [ROBOT]}},
        "ConsumableMonitoringCapability": [
            {"type": t, "subType": s, "remaining": {"value": v, "unit": u}} for t, s, v, u in (
                ("brush", "main", 72, "percent"), ("brush", "side_right", 58, "percent"),
                ("filter", "main", 41, "percent"), ("sensor", "all", 83, "percent"),
                ("mop", "main", 66, "percent"), ("bin", "main", 35, "percent"))],
        "TotalStatisticsCapability": [
            {"type": "count", "value": 214}, {"type": "time", "value": 214 * 2900},
            {"type": "area", "value": 214 * 410000}],
        "KeyLockCapability": {"enabled": False},
        "ObstacleAvoidanceControlCapability": {"enabled": True},
        "PetObstacleAvoidanceControlCapability": {"enabled": True},
        "CarpetModeControlCapability": {"enabled": True},
        "MopExtensionControlCapability": {"enabled": True},
        "MopDockMopAutoDryingControlCapability": {"enabled": True},
        "CleanRouteControlCapability": ("route", "supportedRoutes", "normal",
                                        ["quick", "normal", "intensive", "deep"]),
        "CarpetSensorModeControlCapability": ("mode", "supportedModes", "lift",
                                              ["off", "avoid", "lift"]),
        "MopDockMopWashTemperatureControlCapability": (
            "temperature", "supportedTemperatures", "hot", ["cold", "warm", "hot", "scalding"]),
        "MopDockMopDryingTimeControlCapability": ("duration", "supportedDurations", "3h",
                                                  ["2h", "3h", "4h"]),
        "AutoEmptyDockAutoEmptyIntervalControlCapability": (
            "interval", "supportedIntervals", "normal", ["off", "infrequent", "normal", "frequent"]),
        "SpeakerVolumeControlCapability": {"volume": 45},
        "DoNotDisturbCapability": {"enabled": True, "start": {"hour": 22, "minute": 0},
                                   "end": {"hour": 8, "minute": 0}},
    }

    def capability(self, name, rest):
        if name == "MapSegmentationCapability":
            return [{"__class": "ValetudoMapSegment", "id": room,
                     "name": room_name(room, self.lang)} for room in ROOMS]
        if name == "CurrentStatisticsCapability":
            done = (31 * 60, 268000) if self.cleaning else (52 * 60, 431000)
            return [{"type": "time", "value": done[0]}, {"type": "area", "value": done[1]}]
        said = self.CAPABILITIES[name]
        if isinstance(said, tuple):
            key, supported, value, values = said
            return {supported: values} if rest == "properties" else {key: value}
        return said

    def timers(self):
        """The weekly schedule, in UTC as Valetudo keeps it."""
        fr = self.lang == "fr"
        offset = round(datetime.now().astimezone().utcoffset().total_seconds() / 60)
        out = {}
        for number, (label, days, hour, minute, rooms, mode, enabled) in enumerate((
                ("Toute la maison" if fr else "Whole home", [1, 4], 10, 0, None,
                 "vacuum_and_mop", True),
                ("Cuisine" if fr else "Kitchen", [1, 2, 3, 4, 5], 13, 30, ["17"], "vacuum", True),
                ("Salle de bain" if fr else "Bathroom", [6], 11, 0, ["21"], "mop", True),
                ("Séjour" if fr else "Living room", [0, 3], 17, 0, ["16", "18"], "vacuum", False),
        )):
            shift, minutes = divmod(hour * 60 + minute - offset, 1440)
            action = {"type": "segment_cleanup", "params": {
                "segment_ids": rooms, "iterations": 1, "custom_order": False}} if rooms \
                else {"type": "full_cleanup", "params": {}}
            out[f"timer-{number}"] = {
                "id": f"timer-{number}", "enabled": enabled, "label": label,
                "dow": sorted((d + shift) % 7 for d in days), "hour": minutes // 60,
                "minute": minutes % 60, "action": action, "pre_actions": [
                    {"type": "operation_mode_control", "params": {"value": mode}}]}
        return out

    def valetudo(self, path):
        """The answer to GET /api/v2<path>; KeyError if there is none."""
        name = re.match(r"/robot/capabilities/(\w+)(?:/(\w+))?$", path)
        if name:
            return self.capability(*name.groups())
        up = 6 * 86400 + 5 * 3600
        return {
            "/robot": lambda: {"manufacturer": "Eureka", "modelName": "J15 Pro Ultra",
                               "implementation": "MideaValetudoRobot"},
            "/robot/capabilities": lambda: ["MapSegmentationCapability",
                                            "CurrentStatisticsCapability", *self.CAPABILITIES],
            "/robot/state/attributes": self.attributes,
            "/robot/state/map": self.map,
            "/valetudo/version": lambda: {"release": "2026.12.0", "commit": "0123456789abcdef"},
            "/system/host/info": lambda: {"hostname": "robot", "uptime": up},
            "/system/runtime/info": lambda: {"uptime": up, "phoenix": {"generation": 0}},
            "/ntpclient/status": lambda: {"state": {
                "__class": "ValetudoNTPClientSyncedState", "offset": 12}},
            "/updater/state": lambda: {"__class": "ValetudoUpdaterNoUpdateRequiredState",
                                       "currentVersion": "2026.12.0", "busy": False},
            "/timers": self.timers,
            "/timers/properties": lambda: {
                "supportedActions": ["full_cleanup", "segment_cleanup"],
                "supportedPreActions": ["fan_speed_control", "water_usage_control",
                                        "operation_mode_control"]},
            "/events": lambda: {},
        }[path]()

    # -- Home Assistant -------------------------------------------------------------------------

    def devices(self):
        """What the plugin's template makes of the registries (home/ha_home.py)."""
        now, devices, found = time.time(), {}, []
        for number, device in enumerate(DEVICES):
            room, fr, en, maker, model, integration, its = device
            devices[f"d{number}"] = {"name": fr if self.lang == "fr" else en, "maker": maker,
                                     "model": model, "area": f"room_{room}",
                                     "integration": integration}
            for entity in its:
                state = entity_state(entity, now)
                domain = entity[0].split(".")[0]
                found.append({"id": entity[0], "device": f"d{number}", "area": f"room_{room}",
                              "name": entity_name(device, entity, self.lang), "state": state,
                              "unit": entity[3], "class": entity[4], "domain": domain,
                              "attrs": {"brightness": 180 if domain == "light" else None}})
        return {"areas": {f"room_{r}": room_name(r, self.lang) for r in ROOMS},
                "devices": devices, "entities": found}

    def states(self):
        now = time.time()
        return [{"entity_id": key, "state": entity_state(entity, now), "attributes": {
                    "friendly_name": entity_name(device, entity, self.lang),
                    "unit_of_measurement": entity[3], "device_class": entity[4]}}
                for key, (device, entity) in entities().items()]

    def history(self, start, query):
        """GET /api/history/period/<start>: every change of the entities asked."""
        begin = datetime.fromisoformat(start.replace("Z", "+00:00")).timestamp()
        end = datetime.fromisoformat(query["end_time"][0].replace("Z", "+00:00")).timestamp()
        known, answer = entities(), []
        for key in query["filter_entity_id"][0].split(","):
            if key not in known:
                continue
            entity = known[key][1]
            step = max(420, (end - begin) / 300) if entity[3] else 420
            series, last, t = [], None, begin
            while t <= end:
                state = entity_state(entity, t)
                if state != last:
                    series.append({"entity_id": key, "state": state, "last_changed":
                                   datetime.fromtimestamp(t, timezone.utc).isoformat()})
                    last = state
                t += step
            answer.append(series)
        return answer

    def home_assistant(self, path, query):
        if path.startswith("/history/period/"):
            return self.history(unquote(path[len("/history/period/"):]), query)
        booted = datetime.now(timezone.utc) - timedelta(days=12, hours=3)
        return {
            "/config": lambda: {"location_name": "Maison" if self.lang == "fr" else "Home",
                                "version": "2026.12.3", "time_zone": "Europe/Paris"},
            "/states": self.states,
            "/states/sensor.uptime": lambda: {"state": booted.isoformat()},
        }[path]()

    # -- Kodi -------------------------------------------------------------------------------------

    @staticmethod
    def kodi(method):
        return {
            "Application.GetProperties": {"name": "Kodi", "version": {"major": 21, "minor": 2}},
            "XBMC.GetInfoLabels": {
                "System.Uptime": "3 h 12 min", "System.CPUTemperature": "48 °C",
                "Network.IPAddress": KODI, "System.OSVersionInfo": "LibreELEC 12.0",
                "System.FriendlyName": "Kodi"},
            "Player.GetActivePlayers": [{"playerid": 1, "type": "video"}],
            "Player.GetItem": {"item": {"type": "movie", "label": "Le Voyage dans la Lune",
                                        "title": "Le Voyage dans la Lune", "year": 1902}},
            "Player.GetProperties": {
                "time": {"hours": 0, "minutes": 6, "seconds": 40, "milliseconds": 0},
                "totaltime": {"hours": 0, "minutes": 14, "seconds": 0, "milliseconds": 0},
                "percentage": 47.6, "speed": 1},
        }.get(method, "OK")


class Handler(BaseHTTPRequestHandler):
    """QGIS's proxy: the address asked says which server answers."""

    protocol_version = "HTTP/1.1"
    home = None      # the InventedHome (see serve())

    def log_message(self, *args):
        pass

    def answer(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def stream(self, name, content):
        """Server-sent events: the state now, then after each change."""
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Connection", "close")
        self.end_headers()
        self.close_connection = True
        sent, quiet = None, 0
        while True:
            if sent != self.home.version:
                sent = self.home.version
                data = json.dumps(content(), ensure_ascii=False)
                self.wfile.write(f"event: {name}\ndata: {data}\n\n".encode())
            elif quiet % 10 == 0:
                self.wfile.write(b": sse-keep-alive\n\n")
            self.wfile.flush()
            quiet += 1
            time.sleep(0.5)

    def handle_any(self):
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else b""
        asked = urlsplit(self.path)
        home, path = self.home, asked.path
        try:
            if path in ("/studio/cleaning", "/studio/docked"):   # screenshots_qgis.py
                home.set_cleaning(path.endswith("cleaning"))
                self.answer("OK")
            elif asked.hostname == ROBOT and path.startswith("/api/v2/"):
                path = path[len("/api/v2"):]
                if path == "/robot/state/attributes/sse":
                    self.stream("StateAttributesUpdated", home.attributes)
                elif path == "/robot/state/map/sse":
                    self.stream("MapUpdated", home.map)
                else:
                    self.answer(home.valetudo(path) if self.command == "GET" else "OK")
            elif asked.hostname == HOME_ASSISTANT and path.startswith("/api/"):
                path = path[len("/api"):]
                self.answer(home.devices() if path == "/template"
                            else home.home_assistant(path, parse_qs(asked.query)))
            elif asked.hostname == KODI and path == "/jsonrpc":
                call = json.loads(body)
                self.answer({"jsonrpc": "2.0", "id": call.get("id"),
                             "result": home.kodi(call.get("method"))})
            else:
                self.answer({"error": "not in the invented home"}, 403)
        except KeyError:
            self.answer({"error": f"nothing at {path}"}, 404)
        except (BrokenPipeError, ConnectionError):
            self.close_connection = True

    do_GET = do_POST = do_PUT = do_DELETE = do_HEAD = do_CONNECT = handle_any


def serve(lang):
    """Start the servers of the invented home; (server, port). server.shutdown() ends it."""
    handler = type("HomeHandler", (Handler,), {"home": InventedHome(lang)})
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, server.server_address[1]
