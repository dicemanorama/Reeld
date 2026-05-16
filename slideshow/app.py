"""Main slideshow window."""



from __future__ import annotations



from pathlib import Path



from PySide6.QtCore import Qt, QTimer

from PySide6.QtGui import QAction, QKeySequence

from PySide6.QtWidgets import (

    QApplication,

    QButtonGroup,

    QCheckBox,

    QFileDialog,

    QHBoxLayout,

    QLabel,

    QMainWindow,

    QMessageBox,

    QPushButton,

    QSlider,

    QStatusBar,

    QToolBar,

    QWidget,

)



from slideshow import config

from slideshow.playlist import Playlist

from slideshow.theme import apply_theme

from slideshow.viewport import ImageViewport



FS_EXIT_MARGIN = 16

FS_EXIT_SIZE = 44





class MainWindow(QMainWindow):

    def __init__(self) -> None:

        super().__init__()

        self.setWindowTitle("Reeld")

        self._settings = config.load()

        self._playlist = Playlist()

        self._playing = False

        self._skip_errors: set[Path] = set()



        self._viewport = ImageViewport()

        self.setCentralWidget(self._viewport)

        self._viewport.transition_finished.connect(self._on_transition_finished)

        self._viewport.resized.connect(self._position_fullscreen_exit)



        self._build_fullscreen_exit()

        self._build_toolbar()

        self._build_status_bar()

        self._build_shortcuts()



        self._advance_timer = QTimer(self)

        self._advance_timer.setSingleShot(True)

        self._advance_timer.timeout.connect(self._advance)



        self._apply_settings_to_ui()

        self._restore_geometry()



        last = self._settings.get("last_folder", "")

        if last and Path(last).is_dir():

            self._load_folder(Path(last))



    def _build_fullscreen_exit(self) -> None:

        self._fs_exit_btn = QPushButton("\u00d7", self._viewport)

        self._fs_exit_btn.setObjectName("fsExitButton")

        self._fs_exit_btn.setFixedSize(FS_EXIT_SIZE, FS_EXIT_SIZE)

        self._fs_exit_btn.setCursor(Qt.CursorShape.PointingHandCursor)

        self._fs_exit_btn.setToolTip("Exit fullscreen (Esc)")

        self._fs_exit_btn.clicked.connect(self._exit_fullscreen)

        self._fs_exit_btn.hide()



    def _build_toolbar(self) -> None:

        self._toolbar = QToolBar("Controls", self)

        self._toolbar.setObjectName("mainToolbar")

        self._toolbar.setMovable(False)

        self.addToolBar(self._toolbar)



        open_btn = QPushButton("\U0001f4c2 Open")

        open_btn.setObjectName("iconButton")

        open_btn.setToolTip("Open image folder")

        open_btn.clicked.connect(self._pick_folder)

        self._toolbar.addWidget(open_btn)



        self._toolbar.addSeparator()



        self._play_btn = QPushButton("\u25b6 Play")

        self._play_btn.setObjectName("iconButton")

        self._play_btn.setToolTip("Play / Pause (Space)")

        self._play_btn.clicked.connect(self._toggle_play)

        self._toolbar.addWidget(self._play_btn)



        prev_btn = QPushButton("\u25c0")

        prev_btn.setObjectName("iconButton")

        prev_btn.setToolTip("Previous image (Left)")

        prev_btn.clicked.connect(self._show_previous)

        self._toolbar.addWidget(prev_btn)



        next_btn = QPushButton("\u2192")

        next_btn.setObjectName("iconButton")

        next_btn.setToolTip("Next image (Right)")

        next_btn.clicked.connect(self._show_next)

        self._toolbar.addWidget(next_btn)



        self._toolbar.addSeparator()



        interval_label = QLabel("Interval")

        interval_label.setObjectName("intervalCaption")

        self._toolbar.addWidget(interval_label)



        self._interval_slider = QSlider(Qt.Orientation.Horizontal)

        self._interval_slider.setObjectName("intervalSlider")

        self._interval_slider.setMinimum(1)

        self._interval_slider.setMaximum(60)

        self._interval_slider.setValue(5)

        self._interval_slider.setFixedWidth(120)

        self._interval_slider.setToolTip("Seconds between slides (1–60)")

        self._interval_slider.valueChanged.connect(self._on_interval_changed)

        self._toolbar.addWidget(self._interval_slider)



        self._interval_label = QLabel("5 s")

        self._interval_label.setObjectName("intervalValue")

        self._toolbar.addWidget(self._interval_label)



        self._toolbar.addSeparator()



        order_widget = QWidget()

        order_widget.setObjectName("orderGroup")

        order_layout = QHBoxLayout(order_widget)

        order_layout.setContentsMargins(0, 0, 0, 0)

        order_layout.setSpacing(4)

        self._order_group = QButtonGroup(self)

        self._seq_btn = QPushButton("Sequential")

        self._seq_btn.setCheckable(True)

        self._seq_btn.setToolTip("Show images in folder order")

        self._rand_btn = QPushButton("Random")

        self._rand_btn.setCheckable(True)

        self._rand_btn.setToolTip("Show images in random order")

        self._seq_btn.setChecked(True)

        self._order_group.addButton(self._seq_btn)

        self._order_group.addButton(self._rand_btn)

        self._seq_btn.clicked.connect(lambda: self._set_order("sequential"))

        self._rand_btn.clicked.connect(lambda: self._set_order("random"))

        order_layout.addWidget(self._seq_btn)

        order_layout.addWidget(self._rand_btn)

        self._toolbar.addWidget(order_widget)



        self._toolbar.addSeparator()



        scale_widget = QWidget()

        scale_widget.setObjectName("scaleGroup")

        scale_layout = QHBoxLayout(scale_widget)

        scale_layout.setContentsMargins(0, 0, 0, 0)

        scale_layout.setSpacing(4)

        self._scale_group = QButtonGroup(self)

        self._fit_btn = QPushButton("Fit")

        self._fit_btn.setCheckable(True)

        self._fit_btn.setToolTip("Letterbox image to fit window")

        self._fill_btn = QPushButton("Fill")

        self._fill_btn.setCheckable(True)

        self._fill_btn.setToolTip("Crop image to fill window")

        self._fit_btn.setChecked(True)

        self._scale_group.addButton(self._fit_btn)

        self._scale_group.addButton(self._fill_btn)

        self._fit_btn.clicked.connect(lambda: self._set_scale("fit"))

        self._fill_btn.clicked.connect(lambda: self._set_scale("fill"))

        scale_layout.addWidget(self._fit_btn)

        scale_layout.addWidget(self._fill_btn)

        self._toolbar.addWidget(scale_widget)



        self._toolbar.addSeparator()



        self._transitions_cb = QCheckBox("Transitions")

        self._transitions_cb.setToolTip("Crossfade between images")

        self._transitions_cb.setChecked(True)

        self._transitions_cb.toggled.connect(self._on_transitions_toggled)

        self._toolbar.addWidget(self._transitions_cb)



        self._toolbar.addSeparator()



        fs_btn = QPushButton("\u26f6 Fullscreen")

        fs_btn.setObjectName("iconButton")

        fs_btn.setToolTip("Toggle fullscreen (F)")

        fs_btn.clicked.connect(self._toggle_fullscreen)

        self._toolbar.addWidget(fs_btn)



    def _build_status_bar(self) -> None:

        self._status = QStatusBar(self)

        self._status.setObjectName("mainStatusBar")

        self.setStatusBar(self._status)

        self._status.showMessage("Open a folder to begin")



    def _build_shortcuts(self) -> None:

        for key, slot in (

            (Qt.Key.Key_Space, self._toggle_play),

            (Qt.Key.Key_Left, self._show_previous),

            (Qt.Key.Key_Right, self._show_next),

            (Qt.Key.Key_F, self._toggle_fullscreen),

        ):

            action = QAction(self)

            action.setShortcut(QKeySequence(key))

            action.triggered.connect(slot)

            self.addAction(action)



    def keyPressEvent(self, event) -> None:  # noqa: N802

        if event.key() == Qt.Key.Key_Escape and self.isFullScreen():

            self._exit_fullscreen()

            event.accept()

            return

        super().keyPressEvent(event)



    def closeEvent(self, event) -> None:  # noqa: N802

        self._persist_window_state()

        self._save_settings()

        super().closeEvent(event)



    def _position_fullscreen_exit(self) -> None:

        if not self._fs_exit_btn.isVisible():

            return

        vp = self._viewport

        x = vp.width() - FS_EXIT_SIZE - FS_EXIT_MARGIN

        y = FS_EXIT_MARGIN

        self._fs_exit_btn.move(max(0, x), max(0, y))

        self._fs_exit_btn.raise_()



    def _apply_settings_to_ui(self) -> None:

        sec = int(self._settings.get("interval_sec", 5))

        self._interval_slider.setValue(sec)

        self._interval_label.setText(f"{sec} s")



        order = self._settings.get("order", "sequential")

        if order == "random":

            self._rand_btn.setChecked(True)

        else:

            self._seq_btn.setChecked(True)



        scale = self._settings.get("scale_mode", "fit")

        if scale == "fill":

            self._fill_btn.setChecked(True)

            self._viewport.set_scale_mode("fill")

        else:

            self._fit_btn.setChecked(True)

            self._viewport.set_scale_mode("fit")



        transitions = bool(self._settings.get("transitions", True))

        self._transitions_cb.setChecked(transitions)

        self._viewport.set_transitions_enabled(transitions)



    def _restore_geometry(self) -> None:

        geom = self._settings.get("window_geometry")

        if isinstance(geom, list) and len(geom) == 4:

            self.setGeometry(*[int(v) for v in geom])

        if self._settings.get("was_fullscreen"):

            QTimer.singleShot(0, self._enter_fullscreen)



    def _persist_window_state(self) -> None:

        if not self.isFullScreen():

            g = self.geometry()

            self._settings["window_geometry"] = [g.x(), g.y(), g.width(), g.height()]

        self._settings["was_fullscreen"] = self.isFullScreen()



    def _save_settings(self) -> None:

        self._settings["interval_sec"] = self._interval_slider.value()

        self._settings["order"] = self._playlist.order

        self._settings["scale_mode"] = (

            "fill" if self._fill_btn.isChecked() else "fit"

        )

        self._settings["transitions"] = self._transitions_cb.isChecked()

        if self._playlist.folder:

            self._settings["last_folder"] = str(self._playlist.folder)

        config.save(self._settings)



    def _pick_folder(self) -> None:

        start = self._settings.get("last_folder", "") or str(Path.home())

        folder = QFileDialog.getExistingDirectory(self, "Select image folder", start)

        if folder:

            self._load_folder(Path(folder))



    def _load_folder(self, folder: Path) -> None:

        self._stop_timer()

        self._playing = False

        self._play_btn.setText("\u25b6 Play")

        self._skip_errors.clear()



        order = "random" if self._rand_btn.isChecked() else "sequential"

        paths = self._playlist.load(folder, order)

        self._settings["last_folder"] = str(folder)

        self._save_settings()



        if not paths:

            QMessageBox.information(

                self,

                "No images",

                f"No supported images found in:\n{folder}",

            )

            self._play_btn.setEnabled(False)

            self._status.showMessage(f"No images in {folder.name}")

            return



        self._play_btn.setEnabled(True)

        self._show_current()

        self._update_status()



    def _set_order(self, order: str) -> None:

        self._playlist.set_order(order)

        self._settings["order"] = order

        self._save_settings()

        self._update_status()



    def _set_scale(self, mode: str) -> None:

        self._viewport.set_scale_mode(mode)

        self._settings["scale_mode"] = mode

        self._save_settings()



    def _on_transitions_toggled(self, checked: bool) -> None:

        self._viewport.set_transitions_enabled(checked)

        self._settings["transitions"] = checked

        self._save_settings()



    def _on_interval_changed(self, value: int) -> None:

        self._interval_label.setText(f"{value} s")

        self._settings["interval_sec"] = value

        self._save_settings()

        if self._playing:

            self._schedule_advance()



    def _toggle_play(self) -> None:

        if self._playlist.count == 0:

            return

        self._playing = not self._playing

        self._play_btn.setText("\u23f8 Pause" if self._playing else "\u25b6 Play")

        if self._playing:

            self._schedule_advance()

        else:

            self._stop_timer()



    def _toggle_fullscreen(self) -> None:

        if self.isFullScreen():

            self._exit_fullscreen()

        else:

            self._enter_fullscreen()



    def _enter_fullscreen(self) -> None:

        self._toolbar.hide()

        self.statusBar().hide()

        self._fs_exit_btn.show()

        self.showFullScreen()

        self._position_fullscreen_exit()

        self._settings["was_fullscreen"] = True

        self._save_settings()



    def _exit_fullscreen(self) -> None:

        if not self.isFullScreen():

            return

        self.showNormal()

        self._fs_exit_btn.hide()

        self._toolbar.show()

        self.statusBar().show()

        self._settings["was_fullscreen"] = False

        self._save_settings()



    def _show_current(self) -> None:

        self._try_show(self._playlist.current)



    def _show_next(self) -> None:

        if self._playlist.count == 0:

            return

        self._stop_timer()

        self._try_show(self._playlist.next())



    def _show_previous(self) -> None:

        if self._playlist.count == 0:

            return

        self._stop_timer()

        self._try_show(self._playlist.previous())



    def _try_show(self, path: Path | None) -> None:

        if path is None:

            return

        attempts = 0

        while path and attempts < self._playlist.count:

            self._viewport.show_image(path)

            if self._viewport.current_path == path:

                self._update_status()

                self._position_fullscreen_exit()

                return

            if self._viewport.is_transitioning:

                self._update_status()

                self._position_fullscreen_exit()

                return

            self._skip_errors.add(path)

            self._status.showMessage(f"Skipped unreadable: {path.name}", 3000)

            path = self._playlist.next()

            attempts += 1



    def _advance(self) -> None:

        if not self._playing or self._viewport.is_transitioning:

            return

        self._stop_timer()

        self._try_show(self._playlist.next())



    def _schedule_advance(self) -> None:

        if not self._playing:

            return

        ms = self._interval_slider.value() * 1000

        self._advance_timer.start(ms)



    def _stop_timer(self) -> None:

        self._advance_timer.stop()



    def _on_transition_finished(self) -> None:

        self._update_status()

        if self._playing and not self._viewport.is_transitioning:

            self._schedule_advance()



    def _update_status(self) -> None:

        folder = self._playlist.folder

        current = self._playlist.current

        n = self._playlist.count

        idx = self._playlist.index + 1 if n else 0

        folder_name = folder.name if folder else ""

        file_name = current.name if current else ""

        self._status.showMessage(f"{folder_name}  |  {idx} / {n}  |  {file_name}")





def run() -> None:

    import sys



    QApplication.setHighDpiScaleFactorRoundingPolicy(

        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough

    )

    app = QApplication(sys.argv)

    apply_theme(app)

    window = MainWindow()

    window.show()

    sys.exit(app.exec())

