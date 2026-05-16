"""Markd-inspired dark theme palette and Qt Style Sheet for the slideshow UI."""

from __future__ import annotations

from PySide6.QtGui import QColor, QFont, QFontDatabase, QPalette
from PySide6.QtWidgets import QApplication

# Markd CSS tokens
BG = "#0c0c0c"
SURFACE = "#141414"
SURFACE2 = "#1c1c1c"
SURFACE3 = "#222222"
BORDER = "#2c2c2c"
BORDER2 = "#383838"
ACCENT = "#e8a020"
TEXT = "#cdc5bb"
TEXT_MID = "#9a9088"
TEXT_DIM = "#6a625a"

STYLESHEET = f"""
QMainWindow {{
    background-color: {BG};
}}

QToolBar#mainToolbar {{
    background-color: {SURFACE};
    border: none;
    border-bottom: 1px solid {BORDER};
    spacing: 8px;
    padding: 6px 10px;
}}

QToolBar::separator {{
    background-color: {BORDER};
    width: 1px;
    margin: 4px 8px;
}}

QStatusBar#mainStatusBar {{
    background-color: {SURFACE};
    color: {TEXT_DIM};
    border-top: 1px solid {BORDER};
    font-size: 10px;
    padding: 6px 16px;
}}

QLabel {{
    color: {TEXT};
    background: transparent;
}}

QLabel#intervalCaption {{
    color: {TEXT_DIM};
    font-size: 10px;
}}

QLabel#intervalValue {{
    color: {TEXT_MID};
    font-size: 10px;
}}

QPushButton {{
    background-color: {SURFACE2};
    color: {TEXT};
    border: 1px solid {BORDER};
    border-radius: 0px;
    padding: 6px 14px;
    min-height: 20px;
}}

QPushButton:hover {{
    border-color: {ACCENT};
    color: {ACCENT};
}}

QPushButton:pressed {{
    background-color: {SURFACE3};
}}

QPushButton:checked {{
    background-color: rgba(232, 160, 32, 0.05);
    border-color: {ACCENT};
    color: {ACCENT};
}}

QPushButton:checked:hover {{
    background-color: rgba(232, 160, 32, 0.1);
    border-color: {ACCENT};
    color: {ACCENT};
}}

QPushButton#iconButton {{
    min-width: 36px;
    padding: 6px 10px;
}}

#orderGroup QPushButton,
#scaleGroup QPushButton {{
    min-width: 72px;
    padding: 6px 8px;
}}

QSlider::groove:horizontal {{
    background: {BORDER2};
    height: 3px;
    border-radius: 2px;
}}

QSlider::handle:horizontal {{
    background: {ACCENT};
    width: 13px;
    height: 13px;
    margin: -5px 0;
    border-radius: 7px;
}}

QSlider::handle:horizontal:hover {{
    background: #f0b030;
}}

QSlider::sub-page:horizontal {{
    background: {ACCENT};
    border-radius: 2px;
}}

QCheckBox {{
    color: {TEXT_MID};
    spacing: 6px;
    font-size: 10px;
}}

QCheckBox::indicator {{
    width: 14px;
    height: 14px;
    border-radius: 0px;
    border: 1px solid {BORDER2};
    background: {SURFACE3};
}}

QCheckBox::indicator:checked {{
    background: rgba(232, 160, 32, 0.15);
    border-color: {ACCENT};
}}

QCheckBox::indicator:hover {{
    border-color: {ACCENT};
}}

QPushButton#fsExitButton {{
    background: transparent;
    border: none;
    color: {TEXT_DIM};
    font-size: 28px;
    font-weight: 300;
    padding: 0;
    min-width: 44px;
    min-height: 44px;
    max-width: 44px;
    max-height: 44px;
}}

QPushButton#fsExitButton:hover {{
    color: {TEXT_MID};
    background: transparent;
    border: none;
}}

QPushButton#fsExitButton:pressed {{
    color: {TEXT};
    background: transparent;
    border: none;
}}
"""

UI_FONT_FAMILIES = ["DM Mono", "Consolas", "Courier New"]
DISPLAY_FONT_FAMILIES = ["Bebas Neue", "Arial Narrow", "Impact", "Arial Black"]
DISPLAY_LETTER_SPACING = 8


def _pick_font(families: list[str], point_size: int) -> QFont:
    available = set(QFontDatabase.families())
    for family in families:
        if family in available:
            return QFont(family, point_size)
    return QFont(families[-1], point_size)


def display_font(point_size: int = 64) -> QFont:
    """Bebas Neue–style logo font matching Markd canvas placeholder."""
    font = _pick_font(DISPLAY_FONT_FAMILIES, point_size)
    font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, DISPLAY_LETTER_SPACING)
    return font


def _ui_font() -> QFont:
    return _pick_font(UI_FONT_FAMILIES, 10)


def apply_theme(app: QApplication) -> None:
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(BG))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(TEXT))
    palette.setColor(QPalette.ColorRole.Base, QColor(SURFACE3))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor(SURFACE2))
    palette.setColor(QPalette.ColorRole.Text, QColor(TEXT))
    palette.setColor(QPalette.ColorRole.Button, QColor(SURFACE2))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor(TEXT))
    palette.setColor(QPalette.ColorRole.Highlight, QColor(ACCENT))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor("#000000"))
    palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(SURFACE3))
    palette.setColor(QPalette.ColorRole.ToolTipText, QColor(TEXT))
    app.setPalette(palette)
    app.setFont(_ui_font())
    app.setStyleSheet(STYLESHEET)
