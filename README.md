# Slideshow

Desktop image slideshow for Windows. Pick a folder, play images in sequence or at random, with fit/fill scaling and fade transitions.

## Requirements

- Python 3.10+
- PySide6

## Install and run

```bash
pip install -r requirements.txt
python -m slideshow
```

Settings are stored in `%APPDATA%\Slideshow\config.json` (last folder, interval, order, scale mode, transitions, window geometry).

## Controls

| Action | Control |
|--------|---------|
| Open folder | Toolbar **Open folder** |
| Play / Pause | Toolbar or **Space** |
| Previous / Next | Toolbar or **Left** / **Right** |
| Interval | Slider (1–60 seconds) |
| Order | **Sequential** or **Random** |
| Scale | **Fit** (letterbox) or **Fill** (crop to fill) |
| Transitions | Checkbox |
| Fullscreen | Toolbar or **F** |
| Exit fullscreen | **Esc** or the **×** in the top-right corner |

In fullscreen, only the image and a subtle **×** in the top-right are shown. The toolbar and status bar are hidden.

## Supported formats

`.jpg`, `.jpeg`, `.png`, `.gif`, `.webp`, `.bmp`, `.tif`, `.tiff` (recursive scan).
