"""The plugin's page in QGIS Settings › Options (layout: ``gui/dlg_settings.ui``).

QGIS calls ``apply()`` when the Options dialog is closed with OK (or Apply);
Cancel saves nothing, like the other Options pages.
"""

import os

from qgis.PyQt.QtCore import QDateTime, QLocale, QSize, Qt, QUrl
from qgis.PyQt.QtGui import QDesktopServices
from qgis.PyQt.QtWidgets import (QAbstractItemView, QCheckBox, QHBoxLayout, QLabel, QListWidget,
                                 QPushButton, QToolButton, QVBoxLayout, QWidget,
                                 QFileDialog, QListWidgetItem, QMessageBox,
                                 QStackedWidget)
from qgis.core import QgsSettings
from qgis.gui import QgsFileWidget, QgsOptionsPageWidget, QgsOptionsWidgetFactory

from ..toolbelt import config_backup, online
from ..map import room_groups
from .dlg_about import AboutWidget
from .settings_search import SettingsSearch
from ..toolbelt.i18n import tr
from ..toolbelt.icons import APP_ICON, icon
from ..servers.model import KEY_ACTIVE_ROBOT
from ..servers.editor import ServersEditor
from ..toolbelt.settings import (
    DEFAULT_CAMERA_PORT, KEY_ADVANCED, KEY_CAMERA_URL, KEY_CAMERA_VIEWS, KEY_CAMERA_WIDTH,
    KEY_FFMPEG, KEY_FOLLOW_ROBOT, KEY_HISTORY, KEY_INTERVAL, KEY_LIVE_AT_START,
    KEY_NOTIFY_DOCK, KEY_RDP_COMMAND, KEY_RECORD_JOBS, KEY_ROBOT_PROJECT, KEY_STRIP_DOTS,
    KEY_TAB_ORDER, KEY_TABS_HIDDEN, KEY_TOOLBAR, KEY_TOOLBAR_ORDER, KEY_VNC_COMMAND, PANEL_TABS, PLUGIN_NAME,
    TOOLBAR_CHOICES, TOOLBAR_MAP_TOOLS, WIFI_DEFAULTS, active_robot_id, default_camera_url, load_settings,
    save_servers, set_secret, hidden_tabs, tab_order, toolbar_keys, toolbar_order,
)
from ..toolbelt.ui_loader import load_ui
from ..toolbelt.theme import show_boxes

PAGE_NAME = "ValetudoOptionsPage"   # object name of the page (root of dlg_settings.ui)

UI_WIDGETS = (
    "interval", "robot_project", "live_at_start", "btn_room_groups",
    "camera_url", "ffmpeg", "camera_width", "record_jobs", "camera_views", "notify_dock", "record_history",
    "servers_layout", "chk_advanced", "tabs",
    "backup_folder", "btn_backup_browse", "btn_backup_open", "list_backups",
    "chk_backup_secrets", "btn_backup_save", "btn_backup_load", "btn_backup_load_file",
    "btn_backup_reset", "about_layout",
    "lbl_backup_status",
    *WIFI_DEFAULTS,   # one widget per Wi-Fi survey setting, named like the setting
)


class ValetudoOptionsPage(QgsOptionsPageWidget):
    def __init__(self, parent=None, on_applied=None):
        super().__init__(parent)
        load_ui("dlg_settings.ui", self, UI_WIDGETS)
        self.setObjectName(PAGE_NAME)
        self._on_applied = on_applied
        self.servers_editor = ServersEditor(self)
        self.servers_layout.addWidget(self.servers_editor)
        self.robot_project.setStorageMode(QgsFileWidget.StorageMode.SaveFile)
        self.robot_project.setFilter(tr("QGIS projects (*.qgz *.qgs)"))
        self.robot_project.setDialogTitle(tr("Robot project"))
        self.robot_project.setToolTip(tr(
            "The QGIS project of the robot: its map, history and Wi-Fi maps are kept in "
            "folders next to it. Show on map in a project never saved offers to open it."))
        self._build_panel_tab()
        show_boxes(self, self.list_tabs, self.list_toolbar)
        # A search box above the tabs (added to the form's layout, which is kept)
        self.search = SettingsSearch(self.tabs, self)
        self.layout().insertWidget(0, self.search)   # (root_layout of the form)
        self._fill()
        self._setup_backup()
        self.about_layout.addWidget(AboutWidget(self))
        self.btn_room_groups.setToolTip(room_groups.file_path())
        self.btn_room_groups.clicked.connect(
            lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(room_groups.ensure_file())))

    def _fill(self):
        """Every field from the stored settings (also after loading a backup)."""
        s = QgsSettings()
        cfg = load_settings()
        self.servers_editor.load(cfg["servers"], active_robot_id())
        self.servers_editor.load_programs(cfg["vnc_command"], cfg["rdp_command"])
        self.interval.setValue(cfg["interval_s"])
        self.live_at_start.setChecked(cfg["live_at_start"])
        self.robot_project.setFilePath(cfg["robot_project"])
        # Empty camera URL = derived from the robot address.
        self.camera_url.setText(s.value(KEY_CAMERA_URL, "", type=str))
        self.camera_url.setPlaceholderText(
            default_camera_url(cfg["url"]) or f"tcp://192.168.1.23:{DEFAULT_CAMERA_PORT}")
        self.ffmpeg.setText(cfg["ffmpeg"])
        self.camera_width.setValue(cfg["camera_width"])
        self.record_jobs.setChecked(cfg["record_jobs"])
        self.camera_views.setChecked(cfg["camera_views"])
        self.notify_dock.setChecked(cfg["notify_dock"])
        self.record_history.setChecked(cfg["history"])
        self.chk_advanced.setChecked(cfg["advanced_tools"])
        hidden = hidden_tabs()
        self._fill_tab_order(tab_order(), [key for key in PANEL_TABS if key not in hidden])
        self._fill_toolbar(toolbar_order(), toolbar_keys())
        self.chk_strip_dots.setChecked(cfg["strip_dots"])
        self.chk_follow_robot.setChecked(cfg["follow_robot"])
        kept = online.kept_parts()
        for part, box in self.offline_keep.items():
            box.setChecked(part in kept)
        for key, (_, kind) in WIFI_DEFAULTS.items():
            widget = getattr(self, key)
            if kind is bool:
                widget.setChecked(cfg[key])
            else:
                widget.setValue(cfg[key])

    # -- UI configuration tab: the panel's side tabs, the toolbar ----------------------

    def _build_panel_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        # The robot's side tabs and the toolbar: two lists side by side, to tick and order
        columns = QHBoxLayout()
        self.list_tabs, tabs_default = self._ordered_list(
            columns, tr("Robot tabs"), tr("Tick the tabs to show; drag them, or move the "
                                         "selected one with ▲ ▼: the side tabs of the "
                                         "panel's Robot section follow this order from top "
                                         "to bottom."))
        tabs_default.clicked.connect(lambda: self._fill_tab_order(
            list(PANEL_TABS), self._tab_order_on_screen(checked_only=True)))
        self.list_tabs.itemChanged.connect(self._keep_one_tab)
        labels = {"status_panel": tr("{name} panel").format(name=PLUGIN_NAME),
                  "live": tr("Show on map"), "start": tr("Clean everything"),
                  "home": tr("Return to dock"), "zone": tr("Clean a zone…"), "goto": tr("Go to…"),
                  "drive": tr("Drive by hand…"),
                  "settings": tr("Settings…"), "offline": tr("Stay offline"),
                  "map_views": tr("Map view"),
                  "pick_rooms": tr("Pick rooms on the map"),
                  "place_sensor": tr("Place a sensor on the map"),
                  "edit_restrictions": tr("Edit no-go zones and walls"),
                  "send_restrictions": tr("Send no-go zones and walls to robot…")}
        self._toolbar_labels = labels
        self.list_toolbar, toolbar_default = self._ordered_list(
            columns, tr("Toolbar"), tr("Tick the commands to show; drag them, or move the "
                                      "selected one with ▲ ▼, to order the toolbar from left "
                                      "to right. The map tools appear while Show on map is "
                                      "on; the advanced ones only with Advanced tools."))
        toolbar_default.clicked.connect(lambda: self._fill_toolbar(
            list(TOOLBAR_CHOICES), self._toolbar_on_screen(checked_only=True)))
        layout.addLayout(columns)
        layout.addWidget(QLabel(tr("Applied with OK.")))
        self.chk_strip_dots = QCheckBox(tr("Servers as a coloured dot instead of an "
                                           "On the air / Off the air label"))
        self.chk_strip_dots.setToolTip(tr("Takes less room; hover the dot for the details."))
        self.chk_follow_robot = QCheckBox(tr("Keep the robot in view while Show on map is on"))
        self.chk_follow_robot.setToolTip(tr("Recentres the map when the robot nears the edge "
                                            "of the view. Off: the map stays where you put it."))
        layout.addSpacing(8)
        layout.addWidget(QLabel("<b>" + tr("Status strip") + "</b>"))
        layout.addWidget(self.chk_strip_dots)
        layout.addSpacing(8)
        layout.addWidget(QLabel("<b>" + tr("Map") + "</b>"))
        layout.addWidget(self.chk_follow_robot)
        # Stay offline: the parts still reached
        layout.addSpacing(8)
        layout.addWidget(QLabel("<b>" + tr("Stay offline") + "</b>"))
        hint = QLabel(tr("“Stay offline” (toolbar, menu, the panel's ⋮ menu) stops every "
                         "connection when you are away from home; the map, history and "
                         "recordings kept in the project still work. Still reached while "
                         "offline:"))
        hint.setWordWrap(True)
        layout.addWidget(hint)
        # Each QGIS session starts offline (on by default)
        self.chk_offline_at_start = QCheckBox(tr("Start offline: connect with "
                                                 "“Stay offline” when you need it"))
        self.chk_offline_at_start.setToolTip(tr("Off: QGIS starts online, or offline if "
                                                "the last session ended offline."))
        self.chk_offline_at_start.setChecked(online.starts_offline())
        layout.addWidget(self.chk_offline_at_start)
        self.offline_keep = {}
        for part, text, tip in (
                ("robot", tr("The robot"), tr("Valetudo, the live map, the camera, its SSH")),
                ("home", tr("Home Assistant"), tr("The Home tab, its frame in the Status tab, "
                                                  "the sensors on the map")),
                ("servers", tr("The other servers"), tr("Their frames, web, SSH, remote "
                                                        "desktop, Wake-on-LAN, Kodi, the "
                                                        "Raspberry Pi's Wi-Fi maps"))):
            box = QCheckBox(text)
            box.setToolTip(tip)
            layout.addWidget(box)
            self.offline_keep[part] = box
        layout.addStretch(1)
        self.tabs.insertTab(self.tabs.count() - 2, page, tr("UI configuration"))

    def _fill_tab_order(self, order, shown):
        """The robot's side tabs, in this order, ticked when shown."""
        labels = {"status": tr("Status"), "clean": tr("Clean"), "schedule": tr("Schedule"),
                  "history": tr("History"), "wifi": tr("Wi-Fi"), "camera": tr("Camera"),
                  "robot_settings": tr("Robot settings"),
                  "maintenance": tr("Maintenance"), "terminal": tr("Terminal")}
        self.list_tabs.blockSignals(True)   # (no _keep_one_tab while filling)
        self.list_tabs.clear()
        for key in order:
            item = QListWidgetItem(icon(f"tab_{key}"), labels.get(key, key))
            item.setData(Qt.ItemDataRole.UserRole, key)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Checked if key in shown
                               else Qt.CheckState.Unchecked)
            self.list_tabs.addItem(item)
        self.list_tabs.blockSignals(False)

    def _tab_order_on_screen(self, checked_only=False):
        items = [self.list_tabs.item(i) for i in range(self.list_tabs.count())]
        return [item.data(Qt.ItemDataRole.UserRole) for item in items
                if not checked_only or item.checkState() == Qt.CheckState.Checked]

    def _ordered_list(self, columns, title, hint):
        """A column of the UI configuration tab: a title, a list to tick and order (with
        ▲ ▼), a Default order button and a hint. Returns the list and the button."""
        column = QVBoxLayout()
        column.addWidget(QLabel("<b>" + title + "</b>"))
        row = QHBoxLayout()
        widget = QListWidget()
        widget.setIconSize(QSize(20, 20))
        widget.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        widget.setMinimumHeight(240)
        row.addWidget(widget, 1)
        buttons = QVBoxLayout()
        self._add_move_buttons(buttons, widget)
        row.addLayout(buttons)
        column.addLayout(row)
        default = QPushButton(tr("Default order"))
        column.addWidget(default, 0, Qt.AlignmentFlag.AlignLeft)
        label = QLabel(hint)
        label.setWordWrap(True)
        column.addWidget(label)
        column.addStretch(1)
        columns.addLayout(column, 1)
        return widget, default

    def _keep_one_tab(self, item):
        """At least one robot tab stays shown."""
        if item.checkState() == Qt.CheckState.Unchecked \
                and not self._tab_order_on_screen(checked_only=True):
            item.setCheckState(Qt.CheckState.Checked)

    @staticmethod
    def _add_move_buttons(layout, widget):
        """▲ ▼ for the selected row of a list."""
        for text, tip, step in (("▲", tr("Move up"), -1), ("▼", tr("Move down"), 1)):
            button = QToolButton()
            button.setText(text)
            button.setToolTip(tip)
            button.clicked.connect(lambda _=False, s=step: ValetudoOptionsPage._move(widget, s))
            layout.addWidget(button)
        layout.addStretch(1)

    @staticmethod
    def _move(widget, step):
        row = widget.currentRow()
        target = row + step
        if row < 0 or not 0 <= target < widget.count():
            return
        item = widget.takeItem(row)
        widget.insertItem(target, item)
        widget.setCurrentRow(target)

    def _fill_toolbar(self, order, chosen):
        """The toolbar's commands, in this order, ticked when shown."""
        self.list_toolbar.clear()
        map_hint = tr("Shown in the toolbar while Show on map is on.")
        for key in order:
            text = self._toolbar_labels[key]
            if key in TOOLBAR_MAP_TOOLS:
                text += " " + tr("(with Show on map)")
            item = QListWidgetItem(icon(APP_ICON if key == "status_panel" else key), text)
            item.setData(Qt.ItemDataRole.UserRole, key)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Checked if key in chosen
                               else Qt.CheckState.Unchecked)
            if key in TOOLBAR_MAP_TOOLS:
                item.setToolTip(map_hint)
            self.list_toolbar.addItem(item)

    def _toolbar_on_screen(self, checked_only=False):
        items = [self.list_toolbar.item(i) for i in range(self.list_toolbar.count())]
        return [item.data(Qt.ItemDataRole.UserRole) for item in items
                if not checked_only or item.checkState() == Qt.CheckState.Checked]

    # -- Backup tab -----------------------------------------------------------------

    def _setup_backup(self):
        self.backup_folder.setText(config_backup.folder())
        self.btn_backup_browse.clicked.connect(self._choose_backup_folder)
        self.btn_backup_open.clicked.connect(self._open_backup_folder)
        self.btn_backup_save.clicked.connect(self._save_backup)
        self.btn_backup_load.clicked.connect(self._load_selected_backup)
        self.btn_backup_load_file.clicked.connect(self._load_backup_file)
        self.btn_backup_reset.clicked.connect(self._reset_config)
        self.list_backups.itemDoubleClicked.connect(lambda _item: self._load_selected_backup())
        self.list_backups.currentRowChanged.connect(
            lambda row: self.btn_backup_load.setEnabled(row >= 0))
        self._list_backups()

    def _list_backups(self, select=None):
        self.list_backups.clear()
        for path, stamp in config_backup.backups(self.backup_folder.text()):
            item = QListWidgetItem(QLocale().toString(stamp, QLocale.FormatType.LongFormat))
            item.setData(Qt.ItemDataRole.UserRole, path)
            item.setToolTip(path)
            self.list_backups.addItem(item)
            if path == select:
                self.list_backups.setCurrentItem(item)
        self.btn_backup_load.setEnabled(self.list_backups.currentRow() >= 0)
        if not self.list_backups.count():
            self.lbl_backup_status.setText(tr("No saved configuration in this folder yet."))

    def _choose_backup_folder(self, *_):
        folder = QFileDialog.getExistingDirectory(
            self, tr("Folder of the saved configurations"), self.backup_folder.text())
        if folder:
            self.backup_folder.setText(folder)
            QgsSettings().setValue(config_backup.KEY_BACKUP_DIR, folder)
            self.lbl_backup_status.setText("")
            self._list_backups()

    def _open_backup_folder(self, *_):
        folder = self.backup_folder.text()
        os.makedirs(folder, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(folder))

    def _save_backup(self, *_):
        """Apply the values on screen (as OK does), then save them to a new file."""
        self.apply()
        try:
            path = config_backup.save(self.backup_folder.text(),
                                      self.chk_backup_secrets.isChecked())
        except OSError as exc:
            self.lbl_backup_status.setText("✗ " + tr("Not saved: {error}").format(error=exc))
            return
        self.lbl_backup_status.setText("✓ " + tr("Saved: {file}").format(
            file=os.path.basename(path)))
        self._list_backups(select=path)

    def _load_selected_backup(self, *_):
        item = self.list_backups.currentItem()
        if item is not None:
            self._load_backup(item.data(Qt.ItemDataRole.UserRole))

    def _load_backup_file(self, *_):
        path, _ = QFileDialog.getOpenFileName(
            self, tr("Load a configuration"), self.backup_folder.text(),
            tr("Configurations (*.json)"))
        if path:
            self._load_backup(path)

    def _load_backup(self, path):
        try:
            data = config_backup.read(path)
        except (OSError, ValueError) as exc:
            self.lbl_backup_status.setText("✗ " + tr("Cannot load {file}: {error}").format(
                file=os.path.basename(path), error=exc))
            return
        saved = QDateTime.fromString(data.get("saved", ""), Qt.DateFormat.ISODate)
        when = QLocale().toString(saved, QLocale.FormatType.LongFormat) if saved.isValid() else "?"
        answer = QMessageBox.question(
            self, tr("Load a configuration"),
            tr("Replace the current configuration by the one saved on {date}? "
               "This takes effect at once.").format(date=when)
            + ("\n\n" + tr("It includes tokens and passwords.") if data.get("secrets") else ""))
        if answer != QMessageBox.StandardButton.Yes:
            return
        before = load_settings()
        count, secrets = config_backup.apply(data)
        self._fill()
        self.lbl_backup_status.setText("✓ " + tr(
            "Loaded: {count} settings, {secrets} tokens or passwords, from {date}.").format(
                count=count, secrets=secrets, date=when))
        if self._on_applied is not None and (secrets or load_settings() != before):
            self._on_applied()

    def _reset_config(self, *_):
        """Save a backup of the stored configuration, then go back to the defaults."""
        secrets = self.chk_backup_secrets.isChecked()
        answer = QMessageBox.question(
            self, tr("Reset config"),
            tr("Go back to the default settings? The current configuration is saved "
               "first, so that you can load it back.")
            + "\n\n" + (tr("Tokens and passwords are included in that backup.") if secrets
                         else tr("Tokens and passwords are not included in that backup: "
                                 "tick the box above to keep them.")))
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            path = config_backup.save(self.backup_folder.text(), secrets)
        except OSError as exc:
            self.lbl_backup_status.setText("✗ " + tr("Not reset: the backup failed ({error}).")
                                           .format(error=exc))
            return
        before = load_settings()
        config_backup.reset()
        self._fill()
        self._list_backups(select=path)
        self.lbl_backup_status.setText("✓ " + tr(
            "Reset to the defaults. The previous configuration is in {file}.").format(
                file=os.path.basename(path)))
        if self._on_applied is not None and load_settings() != before:
            self._on_applied()

    def apply(self):
        before = load_settings()
        s = QgsSettings()
        editor = self.servers_editor
        save_servers(editor.servers())
        s.setValue(KEY_ACTIVE_ROBOT, editor.active_robot())
        vnc, rdp = editor.programs()
        s.setValue(KEY_VNC_COMMAND, vnc)
        s.setValue(KEY_RDP_COMMAND, rdp)
        s.setValue(KEY_INTERVAL, self.interval.value())
        s.setValue(KEY_LIVE_AT_START, self.live_at_start.isChecked())
        s.setValue(KEY_ROBOT_PROJECT, self.robot_project.filePath().strip())
        s.setValue(KEY_CAMERA_URL, self.camera_url.text().strip())
        s.setValue(KEY_FFMPEG, self.ffmpeg.text().strip())
        s.setValue(KEY_CAMERA_WIDTH, self.camera_width.value())
        s.setValue(KEY_RECORD_JOBS, self.record_jobs.isChecked())
        s.setValue(KEY_CAMERA_VIEWS, self.camera_views.isChecked())
        s.setValue(KEY_NOTIFY_DOCK, self.notify_dock.isChecked())
        s.setValue(KEY_HISTORY, self.record_history.isChecked())
        s.setValue(KEY_ADVANCED, self.chk_advanced.isChecked())
        s.setValue(KEY_TAB_ORDER, ",".join(self._tab_order_on_screen()))
        shown = self._tab_order_on_screen(checked_only=True)
        s.setValue(KEY_TABS_HIDDEN, ",".join(key for key in self._tab_order_on_screen()
                                             if key not in shown))
        s.setValue(KEY_TOOLBAR_ORDER, ",".join(self._toolbar_on_screen()))
        s.setValue(KEY_TOOLBAR, ",".join(self._toolbar_on_screen(checked_only=True)))
        s.setValue(KEY_STRIP_DOTS, self.chk_strip_dots.isChecked())
        s.setValue(KEY_FOLLOW_ROBOT, self.chk_follow_robot.isChecked())
        online.set_starts_offline(self.chk_offline_at_start.isChecked())
        online.set_kept_parts([part for part, box in self.offline_keep.items()
                               if box.isChecked()])
        secrets_changed, failed = False, False
        for key, value in editor.secret_changes():
            if set_secret(key, value):
                secrets_changed = True
            else:
                failed = True
        if failed:
            from qgis.utils import iface
            iface.messageBar().pushWarning(PLUGIN_NAME, tr(
                "A token or password was not saved: the QGIS master password "
                "is needed to store it encrypted."))
        else:
            editor.secrets_saved()
        for key, (_, kind) in WIFI_DEFAULTS.items():
            widget = getattr(self, key)
            s.setValue(f"valetudo/{key}", widget.isChecked() if kind is bool else widget.value())
        # OK is pressed for any Options page: only react when ours changed something.
        if self._on_applied is not None and (secrets_changed or load_settings() != before):
            self._on_applied()


class ValetudoOptionsFactory(QgsOptionsWidgetFactory):
    """Registered with iface.registerOptionsWidgetFactory() while the plugin is loaded."""

    def __init__(self, on_applied=None):
        super().__init__(PLUGIN_NAME, icon(APP_ICON))
        self._on_applied = on_applied
        self._page = None

    def icon(self):
        return icon(APP_ICON)

    def createWidget(self, parent):
        self._page = ValetudoOptionsPage(parent, self._on_applied)
        return self._page

    def select_page(self, tab=None):
        """Show our page in the open Options dialog, on one of its tabs (tab: "servers",
        "robot", "wifi", "backup", "about"; the objects tab_<key> of the form).

        Backs up showOptionsDialog(currentPage=…), which matches the object
        name of the stacked pages: QGIS may wrap a plugin page in a scroll area.
        """
        widget = self._page
        if tab and widget is not None:
            try:
                page = widget.tabs.findChild(QWidget, f"tab_{tab}")
                if page is not None:
                    widget.tabs.setCurrentWidget(page)
            except RuntimeError:   # the page of a previous, closed dialog
                pass
        try:
            for _ in range(10):   # the dialog's stack is a few levels up at most
                if widget is None:
                    return
                parent = widget.parentWidget()
                if isinstance(parent, QStackedWidget):
                    parent.setCurrentWidget(widget)
                    return
                widget = parent
        except RuntimeError:   # the page of a previous, closed dialog
            pass
