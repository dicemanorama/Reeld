# Reeld

Desktop image slideshow for Windows. Pick a folder, play images in sequence or at random, with fit/fill scaling and crossfade transitions.

## Requirements

- Python 3.10+
- PySide6

## Install and run

**Quick start (Windows):** double-click `launch.bat`. It creates a `venv`, installs dependencies, and runs the app.

**Manual:**

```bash
pip install -r requirements.txt
python -m slideshow
```

Settings are stored in `%APPDATA%\Slideshow\config.json` (last folder, interval, order, scale mode, transitions, window geometry, fullscreen state).

## Controls

| Action | Control |
|--------|---------|
| Open folder | Toolbar **Open** |
| Play / Pause | Toolbar or **Space** |
| Previous / Next | Toolbar or **Left** / **Right** |
| Interval | Slider (1–60 seconds) |
| Order | **Sequential** (natural filename sort) or **Random** |
| Scale | **Fit** (letterbox) or **Fill** (crop to fill) |
| Transitions | Checkbox (crossfade) |
| Fullscreen | Toolbar or **F** |
| Exit fullscreen | **Esc** or the **×** in the top-right corner |

The status bar shows the folder name, slide index (`n / total`), and current filename. Unreadable images are skipped automatically.

In fullscreen, the toolbar and status bar are hidden; only the image, a subtle **REELD** watermark, and a **×** exit control in the top-right are shown. Fullscreen state is restored the next time you launch the app.

## Supported formats

`.jpg`, `.jpeg`, `.png`, `.gif` (animated), `.webp`, `.bmp`, `.tif`, `.tiff` — recursive folder scan.
