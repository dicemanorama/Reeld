"""Image display with fit/fill scaling and fade transitions."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, Qt, Signal
from PySide6.QtGui import QColor, QMovie, QPainter, QPixmap
from PySide6.QtWidgets import QGraphicsOpacityEffect, QLabel, QWidget

from slideshow.theme import BORDER2, display_font

FADE_MS = 400
CHECKER_TILE = 20
CHECKER_LIGHT = QColor("#141414")
CHECKER_DARK = QColor("#0f0f0f")
BRAND_TEXT = "REELD"
BRAND_MARGIN_X_RATIO = 0.06
BRAND_MARGIN_Y_RATIO = 0.10
BRAND_MIN_MARGIN_X = 32
BRAND_MIN_MARGIN_Y = 48


class ImageViewport(QWidget):
    transition_finished = Signal()
    resized = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent)
        self._scale_mode = "fit"
        self._transitions_enabled = True
        self._current_path: Path | None = None
        self._transitioning = False
        self._pending_path: Path | None = None

        self._brand_label = QLabel(BRAND_TEXT, self)
        self._brand_label.setObjectName("brandWatermark")
        self._brand_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self._brand_label.setStyleSheet(f"color: {BORDER2}; background: transparent;")

        self._layer_a = self._make_layer()
        self._layer_b = self._make_layer()
        self._active = 0
        self._brand_label.lower()

        self._fade_out: QPropertyAnimation | None = None
        self._fade_in: QPropertyAnimation | None = None

    def _make_layer(self) -> QLabel:
        label = QLabel(self)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setScaledContents(False)
        label.setStyleSheet("background: transparent;")
        effect = QGraphicsOpacityEffect(label)
        effect.setOpacity(1.0)
        label.setGraphicsEffect(effect)
        return label

    def _active_label(self) -> QLabel:
        return self._layer_a if self._active == 0 else self._layer_b

    def _inactive_label(self) -> QLabel:
        return self._layer_b if self._active == 0 else self._layer_a

    def _opacity_effect(self, label: QLabel) -> QGraphicsOpacityEffect:
        effect = label.graphicsEffect()
        assert isinstance(effect, QGraphicsOpacityEffect)
        return effect

    def set_scale_mode(self, mode: str) -> None:
        self._scale_mode = mode
        if self._current_path:
            self._show_instant(self._current_path, notify=False)

    def set_transitions_enabled(self, enabled: bool) -> None:
        self._transitions_enabled = enabled

    @property
    def current_path(self) -> Path | None:
        return self._current_path

    @property
    def is_transitioning(self) -> bool:
        return self._transitioning

    def show_image(self, path: Path) -> None:
        if self._transitioning:
            self._pending_path = path
            return
        if self._transitions_enabled and self._current_path is not None:
            self._crossfade(path)
        else:
            self._show_instant(path)

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        tile = CHECKER_TILE
        w, h = self.width(), self.height()
        for y in range(0, h, tile):
            for x in range(0, w, tile):
                color = (
                    CHECKER_LIGHT
                    if ((x // tile) + (y // tile)) % 2 == 0
                    else CHECKER_DARK
                )
                painter.fillRect(x, y, tile, tile, color)
        painter.end()
        super().paintEvent(event)

    def _position_brand(self) -> None:
        w, h = self.width(), self.height()
        point_size = max(36, min(64, w // 10))
        self._brand_label.setFont(display_font(point_size))
        self._brand_label.adjustSize()
        x = max(BRAND_MIN_MARGIN_X, int(w * BRAND_MARGIN_X_RATIO))
        y = max(BRAND_MIN_MARGIN_Y, int(h * BRAND_MARGIN_Y_RATIO))
        self._brand_label.move(x, y)
        self._brand_label.lower()

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        rect = self.rect()
        self._layer_a.setGeometry(rect)
        self._layer_b.setGeometry(rect)
        self._position_brand()
        if self._current_path and not self._transitioning:
            self._show_instant(self._current_path, notify=False)
        self.resized.emit()

    def _scaled_pixmap(self, pixmap: QPixmap) -> QPixmap:
        size = self.size()
        if size.width() < 1 or size.height() < 1:
            return pixmap
        if self._scale_mode == "fit":
            return pixmap.scaled(
                size,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        scaled = pixmap.scaled(
            size,
            Qt.AspectRatioMode.KeepAspectRatioByExpanding,
            Qt.TransformationMode.SmoothTransformation,
        )
        x = max(0, (scaled.width() - size.width()) // 2)
        y = max(0, (scaled.height() - size.height()) // 2)
        return scaled.copy(x, y, size.width(), size.height())

    def _stop_movie(self, label: QLabel) -> None:
        movie = label.property("_movie")
        if isinstance(movie, QMovie):
            movie.stop()
        label.clear()
        label.setProperty("_movie", None)

    def _set_label_image(self, label: QLabel, path: Path) -> bool:
        self._stop_movie(label)
        if path.suffix.lower() == ".gif":
            movie = QMovie(str(path))
            if not movie.isValid():
                return False
            label.setProperty("_movie", movie)
            label.setPixmap(QPixmap())
            if self._scale_mode == "fill":
                movie.setScaledSize(self.size())
            label.setMovie(movie)
            movie.start()
            return True
        pixmap = QPixmap(str(path))
        if pixmap.isNull():
            return False
        label.setPixmap(self._scaled_pixmap(pixmap))
        return True

    def _show_instant(self, path: Path, *, notify: bool = True) -> None:
        label = self._active_label()
        if not self._set_label_image(label, path):
            return
        self._opacity_effect(label).setOpacity(1.0)
        label.raise_()
        self._brand_label.lower()
        self._current_path = path
        inactive = self._inactive_label()
        self._stop_movie(inactive)
        self._opacity_effect(inactive).setOpacity(0.0)
        if notify:
            self.transition_finished.emit()

    def _crossfade(self, path: Path) -> None:
        incoming = self._inactive_label()
        if not self._set_label_image(incoming, path):
            return

        self._transitioning = True
        outgoing = self._active_label()
        out_effect = self._opacity_effect(outgoing)
        in_effect = self._opacity_effect(incoming)
        in_effect.setOpacity(0.0)
        incoming.raise_()
        self._brand_label.lower()

        if self._fade_out:
            self._fade_out.stop()
        if self._fade_in:
            self._fade_in.stop()
            self._fade_in.finished.disconnect()

        self._fade_out = QPropertyAnimation(out_effect, b"opacity")
        self._fade_out.setDuration(FADE_MS)
        self._fade_out.setStartValue(1.0)
        self._fade_out.setEndValue(0.0)
        self._fade_out.setEasingCurve(QEasingCurve.Type.InOutQuad)

        self._fade_in = QPropertyAnimation(in_effect, b"opacity")
        self._fade_in.setDuration(FADE_MS)
        self._fade_in.setStartValue(0.0)
        self._fade_in.setEndValue(1.0)
        self._fade_in.setEasingCurve(QEasingCurve.Type.InOutQuad)

        def on_finished() -> None:
            self._active = 1 - self._active
            self._current_path = path
            self._transitioning = False
            self._stop_movie(self._inactive_label())
            self.transition_finished.emit()
            if self._pending_path is not None:
                pending = self._pending_path
                self._pending_path = None
                self.show_image(pending)

        self._fade_in.finished.connect(on_finished)
        self._fade_out.start()
        self._fade_in.start()
