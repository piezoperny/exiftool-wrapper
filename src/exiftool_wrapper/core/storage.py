"""JSON persistence for saved GPS favorites and last-used folder."""

from __future__ import annotations

import json
import os
from dataclasses import asdict
from pathlib import Path

from exiftool_wrapper.core.models import AppSettings, FavoriteLocation


def default_settings_path() -> Path:
    if os.name == "nt":
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return base / "ExifToolFastWrapper" / "settings.json"


def load_settings(path: Path | None = None) -> AppSettings:
    target = path or default_settings_path()
    if not target.is_file():
        return AppSettings()
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
        favs = [FavoriteLocation(**item) for item in data.get("favorites", [])]
        return AppSettings(
            last_folder=data.get("last_folder", ""),
            favorites=favs,
        )
    except Exception:
        return AppSettings()


def save_settings(settings: AppSettings, path: Path | None = None) -> None:
    target = path or default_settings_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "last_folder": settings.last_folder,
        "favorites": [asdict(f) for f in settings.favorites],
    }
    target.write_text(json.dumps(payload, indent=2), encoding="utf-8")
