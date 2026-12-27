"""Photograph HomeQGIS for the manual; runs inside QGIS.

Started by screenshots.py (qgis --code), never by hand: it writes settings, a password and
a history, and refuses any other profile than the throw-away one made for it.

Each picture is a method of Studio registered with @shot, under the name the manual uses
(docs/images/<name>.png). To add one: write a method that brings the panel to the wanted
state and returns the widget to photograph (or saves it itself), and show the picture in a
page. A picture that fails is reported and does not stop the next ones.
"""

import json
import os
import random
import sys
import time
import traceback
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

from qgis.PyQt.QtCore import QDate, QPoint, QPointF, QRect, QRectF, QSize, Qt, QTimer
from qgis.PyQt.QtGui import (QColor, QImage, QLinearGradient, QPainter, QPalette,
                             QPolygonF)
from qgis.PyQt.QtWidgets import (QApplication, QDialog, QDialogButtonBox, QDockWidget,
                                 QScrollArea, QToolBar)
from qgis.core import QgsApplication, QgsPointXY, QgsProject, QgsRectangle, QgsSettings
from qgis.utils import iface, plugins

ORDER = json.loads(os.environ.get("HOMEQGIS_SCREENSHOTS", "{}"))
WAIT_S = 30      # left to the plugin to show what is expected
PANEL_WIDTH, HOME_WIDTH = 480, 660   # px, the second for the list of the devices
TITLE = 28       # px: the title bar drawn over a window (the system's is not ours)
SHOTS = []       # (name, method), in order


def shot(name):
    """Register a method of Studio as the picture name."""
    def register(method):
        SHOTS.append((name, method))
        return method
    return register


def pump(seconds=0.3):
    """Let QGIS work (events, drawing, answers of the servers)."""
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        QApplication.processEvents()
        time.sleep(0.01)


def say(french, english):
    """An invented name: French, or English for every other language."""
    return french if ORDER["lang"] == "fr" else english


class Studio:
    def __init__(self):
        sys.path.insert(0, ORDER["scripts"])
        import screenshots_home
        self.home = screenshots_home
        self.out = Path(ORDER["out"])
        self.taken, self.failed, self.finished = [], [], False
        self.current = "start"
        self.main, self.canvas = iface.mainWindow(), iface.mapCanvas()
        self.plugin = plugins["homeQGIS"]
        self.panel = None

    # -- camera --------------------------------------------------------------------------

    def photograph(self, widget):
        """The picture of a widget: one pixel per point (times --scale), even on a screen
        that has two (macOS, Windows at 150 %)."""
        scale = ORDER["scale"]
        image = QImage(widget.size() * scale, QImage.Format.Format_RGB32)
        image.setDevicePixelRatio(scale)
        image.fill(widget.palette().color(QPalette.ColorRole.Window))
        widget.render(image)
        return image

    def save(self, image):
        name = f"{self.current}.png"
        if image.isNull() or not image.save(str(self.out / name)):
            raise OSError(f"cannot write {name}")
        self.taken.append(name)
        self.write_report()

    def save_window(self, window):
        """A window alone, with a title bar and a border."""
        inside, scale = self.photograph(window), ORDER["scale"]
        size = QSize(window.width() + 2, window.height() + TITLE + 2)
        image = QImage(size * scale, QImage.Format.Format_RGB32)
        image.setDevicePixelRatio(scale)
        colors = window.palette()
        image.fill(colors.color(QPalette.ColorRole.Window).darker(160))
        painter = QPainter(image)
        bar = QRect(1, 1, window.width(), TITLE)
        painter.fillRect(bar, colors.color(QPalette.ColorRole.Window).darker(112))
        painter.setPen(colors.color(QPalette.ColorRole.WindowText))
        painter.setFont(window.font())
        painter.drawText(bar, Qt.AlignmentFlag.AlignCenter, window.windowTitle())
        painter.drawImage(QPoint(1, TITLE + 1), inside)
        painter.end()
        self.save(image)

    def dialog(self, opening, prepare=None, size=None):
        """Photograph the window that opening() shows, and close it without saving. Most
        windows are modal: opening() returns once they are closed, so a timer takes the
        picture meanwhile."""
        problem, seen = [], []

        def look():
            window = QApplication.activeModalWidget()
            if window is None or seen:
                return
            seen.append(window)
            try:
                if size:
                    window.resize(*size)
                if prepare:
                    prepare(window)
                pump(0.8)
                self.save_window(window)
            except Exception as exc:   # told by run()
                problem.append(exc)
            finally:
                window.reject() if isinstance(window, QDialog) else window.close()

        timer = QTimer()
        timer.timeout.connect(look)
        timer.start(300)
        try:
            opening()
        finally:
            timer.stop()
        if problem:
            raise problem[0]
        if not seen:
            raise RuntimeError("the window did not open")

    def wait(self, ready, what):
        end = time.monotonic() + WAIT_S
        while not ready():
            if time.monotonic() > end:
                raise RuntimeError(f"{what}: nothing after {WAIT_S} s")
            pump(0.1)
        pump()

    def write_report(self):
        """After each picture: a crash of QGIS leaves what was done."""
        Path(ORDER["report"]).write_text(json.dumps(
            {"taken": self.taken, "failed": self.failed, "finished": self.finished},
            ensure_ascii=False), encoding="utf-8")

    # -- the plugin, in the invented home ------------------------------------------------------

    def module(self, name):
        """A module of the plugin, e.g. "servers.model"."""
        return __import__(f"homeQGIS.{name}", fromlist=["_"])

    def no_ssh(self):
        """SSH does not go through the proxy: no connection is ever tried. The servers say
        what they would, and the consoles stay closed (see terminal())."""
        survey = self.module("wifi.robot_survey").RobotSurvey
        console = self.module("servers.ssh_console").SshConsole
        now = int(time.time())
        said = {
            self.home.RASPBERRY: ("raspberrypi", "aarch64", 19 * 86400 + 7200,
                                  "0.21 4", "3884412 2914300", "61000000 14300000", "47200"),
            self.home.NUC: ("nuc", "x86_64", 34 * 86400 + 18000,
                            "0.42 8", "16180412 9914300", "240000000 87300000", "41000")}

        def run(runner, operation, host, *_args, **_options):
            def answer():
                if operation == "host_info" and host in said:
                    name, cpu, up, load, memory, disk, heat = said[host]
                    runner.finished.emit(operation, True, "\n".join((
                        name, f"Linux {name} 6.12.0 {cpu} GNU/Linux", host,
                        str(now + 1), str(up), f"load {load}", f"mem {memory}",
                        f"disk {disk}", f"temp {heat}")), "")
                else:
                    runner.finished.emit(operation, False, "", "")
            QTimer.singleShot(50, answer)
        survey.run = run
        console.start = lambda *_args, **_options: None

    def write_settings(self):
        """The servers of the invented home, and the plugin's options."""
        settings, model = self.module("toolbelt.settings"), self.module("servers.model")
        manager = QgsApplication.authManager()
        manager.setPasswordHelperEnabled(False)   # nothing in the system's wallet
        manager.setMasterPassword("screenshots", True)
        home = self.home
        robot = model.new_server("valetudo", url=f"http://{home.ROBOT}")
        assistant = model.new_server("ha", url=f"http://{home.HOME_ASSISTANT}:8123")
        servers = [
            robot, assistant,
            model.new_server("rpi", host=home.RASPBERRY, rd_protocol="vnc"),
            model.new_server("linux", say("Serveur du bureau", "Office server"),
                             host=home.NUC, user="admin", mac="02:00:00:00:00:40",
                             web_url=f"https://{home.NUC}:9090"),
            model.new_server("kodi", url=f"http://{home.KODI}:8080"),
        ]
        self.servers = {server["type"]: server for server in servers}
        settings.save_servers(servers)
        settings.set_secret(model.secret_key(assistant, "token"), "invented")
        store = QgsSettings()
        store.setValue(settings.KEY_RECORD_JOBS, False)     # no camera to record
        store.setValue(settings.KEY_CAMERA_VIEWS, False)
        store.setValue(settings.KEY_STRIP_DOTS, True)
        store.setValue(settings.KEY_ROBOT_PROJECT, ORDER["project"])
        names = {room: home.room_name(room, ORDER["lang"]) for room in home.ROOMS}
        groups = self.module("map.room_groups")
        Path(groups.file_path()).write_text(
            f"[{say('Pièces d’eau', 'Wet rooms')}]\n{names['17']}\n{names['21']}\n"
            f"[{say('Nuit', 'Night')}]\n{names['19']}\n{names['20']}\n", encoding="utf-8")
        favourites = self.module("toolbelt.favourites")
        for title, rooms in ((say("Après le repas", "After dinner"), ("17", "16")),
                             (say("Chambres", "Bedrooms"), ("19", "20"))):
            favourites.save(settings.active_robot_id(), {
                "name": title, "rooms": [[r, names[r]] for r in rooms],
                "passes": 1, "presets": {}})

    def write_history(self):
        """Outings of the last days, today's included: they never took place."""
        store = self.module("history.store")
        home, lang = self.home, ORDER["lang"]
        folder, writer = store.history_folder(), store.HistoryStore()
        os.makedirs(folder, exist_ok=True)
        now = datetime.now()
        plans = [(["17"], 13, 30), (["16", "18"], 20, 30), (["19", "20"], 10, 0)]
        for back in range(6):
            day = now - timedelta(days=back)
            for number, (rooms, hour, minute) in enumerate(plans):
                if back > 1 and number == back % 3 or back == 0 and number == 1:
                    continue
                start = day.replace(hour=hour, minute=minute, second=0, microsecond=0)
                if start > now - timedelta(minutes=50):   # still to come: earlier in the day
                    start = now.replace(hour=0, minute=5 + 25 * number, second=0, microsecond=0)
                self.write_outing(store, writer, folder, start.timestamp(), rooms,
                                  home, lang)

    def write_outing(self, store, writer, folder, start, rooms, home, lang):
        way = home.sampled(home.journey(rooms), 7)   # 35 cm every 2 s
        places = [(x, -y) for x, y in map(home.centimetres, way)]   # QGIS: y upwards
        clean = next(i for i, (x, y) in enumerate(way)
                     if home.FLOOR.get((round(x), round(y))) == rooms[0])
        back = len(way) - max(3, len(home.sampled(home.journey(rooms)[-3:], 7)))
        activity = ["transit" if i < clean else "cleaning" if i < back else "return"
                    for i in range(len(way))]
        outing = f"{int(start)}"
        area = sum(1 for room in home.FLOOR.values() if room in rooms) * 0.0025
        distance = len(way) * 0.35
        writer.write(
            folder,
            points=[dict(time=start + 2 * i, pos=pos, activity=activity[i], outing=outing,
                         state="cleaning", battery=100 - i // 40, wifi_dbm=-52 - i % 9)
                    for i, pos in enumerate(places)],
            segments=[dict(outing=outing, activity=kind, start=start + 2 * a,
                           end=start + 2 * b, duration_s=2 * (b - a), geometry=places[a:b + 1],
                           distance_m=round((b - a) * 0.35, 1), scheduled=True)
                      for kind, a, b in (("transit", 0, clean), ("cleaning", clean, back),
                                         ("return", back, len(way) - 1)) if b > a],
            outings=[dict(outing=outing, start=start, end=start + 2 * len(way),
                          duration_s=2 * len(way), distance_m=round(distance, 1),
                          activities=["cleaning"], job_type="both", scheduled=True,
                          rooms=[home.room_name(r, lang) for r in rooms],
                          area_m2=round(area, 1), result="finished", geometry=places)])

    def prepare(self):
        """The window, the project and the home, before the first picture."""
        self.no_ssh()
        if ORDER["theme"]:
            QgsApplication.setUITheme(ORDER["theme"])
        self.write_settings()
        iface.newProject(False)
        project = Path(ORDER["project"])
        project.parent.mkdir(parents=True)
        QgsProject.instance().setFileName(str(project))
        QgsProject.instance().write()
        self.write_history()
        size = QSize(*ORDER["size"])
        self.main.showNormal()
        self.main.setFixedSize(size)
        pump()
        if self.main.size() != size:
            raise RuntimeError("QGIS does not take the size asked: screen too small? (--hidden)")
        self.module("toolbelt.online").set_offline(False)
        self.plugin.act["offline"].setChecked(False)
        self.plugin._on_settings_applied()
        self.plugin.sensors.set_config([
            dict(zip(("entity_id", "x", "y"), (entity, *self.home.centimetres(pixel))))
            for entity, pixel in self.home.PLACED.items()])
        self.panel = self.plugin.panel
        for dock in self.main.findChildren(QDockWidget):
            if dock.parentWidget() is self.main:
                dock.setVisible(dock is self.panel or dock.objectName() == "Layers")
        for bar in self.main.findChildren(QToolBar):
            if bar.parentWidget() is self.main:
                bar.setVisible(bar is self.plugin.toolbar
                               or bar.objectName() in ("mFileToolBar", "mMapNavToolBar"))
        self.panel.show()
        self.panel.raise_()
        self.docks(PANEL_WIDTH)
        self.wait(lambda: self.panel._segments and self.panel.capabilities, "the robot")

    def docks(self, width):
        """The panel's width; the layers beside the map."""
        layers = self.main.findChild(QDockWidget, "Layers")
        self.main.resizeDocks([layers, self.panel], [round(ORDER["size"][0] * 0.18), width],
                              Qt.Orientation.Horizontal)
        pump()

    def robot_cleans(self, cleaning):
        """Send the robot out, or back on its dock."""
        if (self.panel._state == "cleaning") != cleaning:
            url = f"http://127.0.0.1:{ORDER['port']}/studio/{'cleaning' if cleaning else 'docked'}"
            urllib.request.build_opener(urllib.request.ProxyHandler({})).open(url).read()
            state = "cleaning" if cleaning else "docked"
            self.wait(lambda: self.panel._state == state, "the robot's state")
            self.panel.refresh()
            pump(1)

    def on_the_map(self):
        """"Show on map", the whole home in view."""
        live = self.plugin.act["live"]
        if not live.isChecked():
            live.trigger()
        self.wait(lambda: any(layer.customProperty("domotiqgis/role") == "map/rooms"
                              or layer.featureCount() > 5
                              for layer in QgsProject.instance().mapLayers().values()),
                  "the map")
        low, high = self.home.centimetres((-12, -12)), self.home.centimetres((212, 172))
        self.canvas.setExtent(QgsRectangle(QgsPointXY(low[0], -high[1]),
                                           QgsPointXY(high[0], -low[1])))
        self.canvas.refresh()
        pump(0.5)
        end = time.monotonic() + WAIT_S
        while self.canvas.isDrawing() and time.monotonic() < end:
            pump(0.1)

    def tab(self, key):
        """A tab of the panel, from its top; returns the panel, to photograph."""
        self.panel.show_tab(key)
        for area in self.panel.findChildren(QScrollArea):
            area.verticalScrollBar().setValue(0)
        pump(0.8)
        return self.panel.widget()

    # -- pictures: the robot on its dock ------------------------------------------------------------

    @shot("schedule")
    def schedule(self):
        page = self.tab("schedule")
        self.wait(lambda: self.panel.timers.topLevelItemCount() > 3, "the schedule")
        return page

    @shot("history")
    def history(self):
        page, tab = self.tab("history"), self.panel.history_tab
        tab.date.setDate(QDate.currentDate().addDays(-1))   # yesterday: a whole day
        tab.refresh()
        self.wait(lambda: tab.tree.topLevelItemCount() > 2, "the outings")
        return page

    @shot("wifi")
    def wifi(self):
        """Ten minutes of signal, the robot going through a room further away."""
        page, chance = self.tab("wifi"), random.Random(5)   # (the same graph each time)
        self.panel.sparkline.samples = [
            (time.monotonic() - 590 + 10 * i,
             -57 + round(6 * chance.random()) - (11 if 24 < i < 34 else 0)) for i in range(59)
        ] + [(time.monotonic(), -54)]
        self.panel.sparkline.update()
        return page

    @shot("robot-settings")
    def robot_settings(self):
        page, box = self.tab("robot_settings"), self.panel.box_robot_settings
        box.load(force=True)
        self.wait(lambda: all(w.isEnabled() for w in box._widgets.values()
                              if hasattr(w, "isEnabled")), "the robot's settings")
        return page

    @shot("maintenance")
    def maintenance(self):
        self.tab("maintenance")
        self.wait(lambda: self.panel.consumables_form.rowCount(), "the consumables")
        self.panel.box_valetudo.setCollapsed(False)
        pump(1)
        return self.tab("maintenance")   # (from its top again)

    @shot("servers")
    def servers_status(self):
        page = self.tab("status")
        self.wait(lambda: all(e["block"].ok for e in self.panel._server_entries), "the servers")
        return page

    @shot("terminal")
    def terminal(self):
        sid = self.servers["linux"]["id"]
        self.panel.open_terminal(sid, "console")
        page = self.tab("terminal")
        view = next(v for v in self.panel.consoles if v.page.isVisible())
        view.session.is_open = lambda: True   # as if connected
        view._on_state("ready", self.home.NUC)
        for line, kind in (
                ("admin@nuc:~$ uptime", "command"),
                (" 18:42:07 up 34 days,  5:00,  1 user,  load average: 0.42, 0.38, 0.35", "out"),
                ("admin@nuc:~$ df -h /", "command"),
                ("Filesystem      Size  Used Avail Use% Mounted on", "out"),
                ("/dev/nvme0n1p2  229G   84G  134G  39% /", "out"),
                ("admin@nuc:~$ docker ps --format '{{.Names}}: {{.Status}}'", "command"),
                ("homeassistant: Up 12 days", "out"), ("mosquitto: Up 34 days", "out"),
                ("zigbee2mqtt: Up 34 days", "out")):
            view.append(line, kind)
        pump()
        self.panel.lbl_feedback.setVisible(False)
        pump(0.1)
        image = self.photograph(page)
        del view.session.is_open
        self.panel.close_terminal()
        return image

    def home_list(self):
        self.docks(HOME_WIDTH)
        page, tab = self.tab("home"), self.panel.home_tab
        self.wait(lambda: tab.tree.topLevelItemCount() and tab._spark, "Home Assistant")
        return page, tab

    @shot("home")
    def home_section(self):
        page, tab = self.home_list()
        tab.splitter.setSizes([1000, 0])
        pump()
        return page

    @shot("home-detail")
    def home_detail(self):
        page, tab = self.home_list()
        tab.splitter.setSizes([300, 400])
        tree = tab.tree
        for i in range(tree.topLevelItemCount()):
            group = tree.topLevelItem(i)
            if group.text(0).startswith(self.home.room_name("16", ORDER["lang"])):
                item = next(group.child(j) for j in range(group.childCount())
                            if say("Thermomètre", "thermometer") in group.child(j).text(0))
                tree.setCurrentItem(item)
                tree.scrollToItem(group, tree.ScrollHint.PositionAtTop)
        self.wait(lambda: tab.detail.chart.series, "the graphs")
        return page

    # -- pictures: windows ---------------------------------------------------------------------------

    @shot("setup-assistant")
    def setup_assistant(self):
        self.dialog(self.plugin.run_setup, lambda wizard: wizard.next())

    @shot("settings-servers")
    def settings_servers(self):
        def choose(_window):
            page = self.plugin.options_factory._page
            self.plugin.options_factory.select_page("servers")
            page.servers_editor.list.setCurrentRow(3)
        self.dialog(self.plugin.configure, choose, size=(1240, 760))

    @shot("app-launcher")
    def app_launcher(self):
        def fill(window):   # not the throw-away folder
            window.project.lineEdit().setText(say("/home/camille/HomeQGIS/robot.qgz",
                                                  "/home/alex/HomeQGIS/robot.qgz"))
            window.buttons.button(QDialogButtonBox.StandardButton.Ok).setEnabled(True)
        self.dialog(self.plugin.create_app_launcher, fill)

    # -- pictures: the robot at work --------------------------------------------------------------------

    @shot("clean")
    def clean(self):
        self.robot_cleans(False)
        self.panel.rooms_ctl.set_checked(["17", "21"])
        self.panel.rooms.expandAll()
        page = self.tab("clean")
        return page

    @shot("panel")
    def whole_panel(self):
        self.robot_cleans(True)
        self.panel.rooms_ctl.set_checked([])
        return self.tab("clean")

    @shot("strip")
    def strip(self):
        self.robot_cleans(True)
        self.tab("clean")
        return self.panel.strip

    @shot("camera")
    def camera(self):
        """No robot, no camera: the image is a drawing, and it does not hide it."""
        self.robot_cleans(True)
        page, widget = self.tab("camera"), self.panel.camera
        widget.stream.start = lambda *_args, **_options: None
        widget._on_state("playing", "1.2")
        widget._on_frame(self.living_room())
        pump()
        return page

    @staticmethod
    def living_room(width=960, height=540):
        """The living room as a robot sees it, from the floor."""
        image = QImage(width, height, QImage.Format.Format_RGB32)
        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        horizon = height * 0.52

        def shape(color, *points):
            painter.setBrush(QColor(color))
            painter.drawPolygon(QPolygonF([QPointF(x * width, y * height) for x, y in points]))
        wall = QLinearGradient(0, 0, 0, horizon)
        wall.setColorAt(0, QColor("#cfc8bb"))
        wall.setColorAt(1, QColor("#e4ded2"))
        painter.fillRect(QRectF(0, 0, width, horizon), wall)
        ground = QLinearGradient(0, horizon, 0, height)
        ground.setColorAt(0, QColor("#8d6b48"))
        ground.setColorAt(1, QColor("#b98d5f"))
        painter.fillRect(QRectF(0, horizon, width, height - horizon), ground)
        painter.setPen(QColor(90, 62, 38, 110))
        for i in range(-14, 15):   # the floorboards, towards the horizon
            painter.drawLine(QPointF(width / 2 + i * 14, horizon),
                             QPointF(width / 2 + i * 190, height))
        painter.setPen(Qt.PenStyle.NoPen)
        shape("#f4f1ea", (0, .5), (1, .5), (1, .525), (0, .525))                 # skirting board
        shape("#dfeaf2", (.66, 0), (.9, 0), (.9, .5), (.66, .5))                 # patio door
        shape("#fafafa", (.775, 0), (.785, 0), (.785, .5), (.775, .5))
        shape("#5b7a8c", (.05, .2), (.46, .2), (.46, .56), (.05, .56))           # sofa
        shape("#4c6979", (.05, .4), (.46, .4), (.48, .6), (.03, .6))
        shape("#e0a458", (.12, .27), (.21, .25), (.22, .4), (.13, .41))          # cushion
        shape("#3b2c20", (.06, .6), (.08, .6), (.08, .66), (.06, .66))
        shape("#3b2c20", (.43, .6), (.45, .6), (.45, .66), (.43, .66))
        shape("#a8483f", (.2, .74), (.72, .74), (.86, .92), (.08, .92))          # rug
        shape("#c4675c", (.24, .765), (.69, .765), (.79, .895), (.16, .895))
        shape("#6b4a2f", (.56, .44), (.64, .44), (.64, .47), (.56, .47))         # side table
        shape("#54381f", (.575, .47), (.585, .47), (.585, .6), (.575, .6))
        shape("#54381f", (.615, .47), (.625, .47), (.625, .6), (.615, .6))
        painter.end()
        return image

    @shot("map")
    def map(self):
        self.robot_cleans(True)
        self.on_the_map()
        self.tab("clean")
        self.panel.hide()
        pump(1)
        self.on_the_map()
        image = self.photograph(self.main)
        self.panel.show()
        return image

    @shot("overview")
    def overview(self):
        self.robot_cleans(True)
        self.panel.show()
        self.docks(PANEL_WIDTH)
        self.tab("clean")
        self.on_the_map()
        return self.main

    # ------------------------------------------------------------------------------------------------------

    def run(self):
        self.prepare()
        only = [word.lower() for word in ORDER["only"]]
        for name, method in SHOTS:
            if only and not any(word in name for word in only):
                continue
            self.current = name
            try:
                self.docks(PANEL_WIDTH)
                result = method(self)
                if result is not None:
                    iface.messageBar().clearWidgets()
                    self.main.statusBar().clearMessage()
                    self.panel.lbl_feedback.setVisible(False)   # passing messages
                    pump(0.1)
                    self.save(result if isinstance(result, QImage) else self.photograph(result))
            except Exception as exc:   # reported, then the next one
                traceback.print_exc()
                self.failed.append((name, f"{type(exc).__name__}: {exc}"))
            self.write_report()
        if not self.taken and not self.failed:
            names = ", ".join(name for name, _method in SHOTS)
            self.failed.append((" ".join(only), f"no such picture among {names}"))


def start():
    """Take the pictures, then leave QGIS at once: os._exit(), since a normal exit would
    ask to save the project (the profile is thrown away)."""
    studio = None
    try:
        studio = Studio()
        studio.run()
        studio.finished = True
    except Exception as exc:   # told by screenshots.py
        traceback.print_exc()
        if studio is not None:
            studio.failed.append((studio.current, f"{type(exc).__name__}: {exc}"))
    finally:
        if studio is not None:
            studio.write_report()
        sys.stdout.flush()
        os._exit(0)


def is_our_profile():
    """Only the throw-away profile: the script writes settings and a password."""
    return bool(ORDER) and Path(QgsApplication.qgisSettingsDirPath()).resolve() \
        == Path(ORDER["profile"]).resolve()


if is_our_profile():
    QTimer.singleShot(3000, start)
else:
    print("screenshots_qgis.py is started by scripts/screenshots.py")
