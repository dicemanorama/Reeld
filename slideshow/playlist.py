"""Image folder scanning and playback order."""

from __future__ import annotations

import random
import re
from pathlib import Path

IMAGE_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".gif",
    ".webp",
    ".bmp",
    ".tif",
    ".tiff",
}


def natural_key(path: Path) -> list[str | int]:
    """Sort key so img2 comes before img10."""
    parts: list[str | int] = []
    for chunk in re.split(r"(\d+)", path.name.lower()):
        if chunk.isdigit():
            parts.append(int(chunk))
        else:
            parts.append(chunk)
    return parts


def scan_images(folder: Path) -> list[Path]:
    """Recursively collect image files under folder."""
    if not folder.is_dir():
        return []
    files: list[Path] = []
    for path in folder.rglob("*"):
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS:
            files.append(path)
    return files


class Playlist:
    def __init__(self) -> None:
        self._paths: list[Path] = []
        self._index = 0
        self._order = "sequential"
        self._folder: Path | None = None

    @property
    def folder(self) -> Path | None:
        return self._folder

    @property
    def paths(self) -> list[Path]:
        return self._paths

    @property
    def index(self) -> int:
        return self._index

    @property
    def count(self) -> int:
        return len(self._paths)

    @property
    def order(self) -> str:
        return self._order

    @property
    def current(self) -> Path | None:
        if not self._paths:
            return None
        return self._paths[self._index]

    def load(self, folder: Path, order: str = "sequential") -> list[Path]:
        self._folder = folder
        self._order = order
        self._paths = scan_images(folder)
        self._apply_order()
        self._index = 0
        return list(self._paths)

    def set_order(self, order: str) -> None:
        if order == self._order:
            return
        self._order = order
        current = self.current
        self._apply_order()
        if current and current in self._paths:
            self._index = self._paths.index(current)
        else:
            self._index = 0

    def _apply_order(self) -> None:
        if self._order == "sequential":
            self._paths.sort(key=natural_key)
        else:
            random.shuffle(self._paths)

    def next(self) -> Path | None:
        if not self._paths:
            return None
        at_end = self._index >= len(self._paths) - 1
        if at_end:
            if self._order == "random":
                random.shuffle(self._paths)
            self._index = 0
        else:
            self._index += 1
        return self.current

    def previous(self) -> Path | None:
        if not self._paths:
            return None
        if self._index <= 0:
            self._index = len(self._paths) - 1
        else:
            self._index -= 1
        return self.current

    def go_to(self, index: int) -> Path | None:
        if not self._paths:
            return None
        self._index = max(0, min(index, len(self._paths) - 1))
        return self.current
