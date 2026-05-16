"""Persisted user settings."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

DEFAULTS: dict[str, Any] = {
    "last_folder": "",
    "interval_sec": 5,
    "order": "sequential",
    "scale_mode": "fit",
    "transitions": True,
    "window_geometry": [100, 100, 1024, 768],
    "was_fullscreen": False,
}


def config_dir() -> Path:
    base = os.environ.get("APPDATA") or os.environ.get("XDG_CONFIG_HOME")
    if base:
        path = Path(base) / "Slideshow"
    else:
        path = Path.home() / ".slideshow"
    path.mkdir(parents=True, exist_ok=True)
    return path


def config_path() -> Path:
    return config_dir() / "config.json"


def load() -> dict[str, Any]:
    path = config_path()
    if not path.is_file():
        return dict(DEFAULTS)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return dict(DEFAULTS)
    merged = dict(DEFAULTS)
    merged.update(data)
    return merged


def save(settings: dict[str, Any]) -> None:
    path = config_path()
    out = {k: settings.get(k, DEFAULTS[k]) for k in DEFAULTS}
    path.write_text(json.dumps(out, indent=2), encoding="utf-8")
