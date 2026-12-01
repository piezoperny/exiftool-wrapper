"""Locate the ExifTool executable across frozen PyInstaller, dev checkout, and system PATH."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path


def find_exiftool(repo_root: Path | None = None) -> Path | None:
    """Return path to exiftool executable, or None if not found."""
    candidates: list[Path] = []

    # 1. Frozen PyInstaller bundle
    if getattr(sys, "frozen", False):
        exe_dir = Path(sys.executable).resolve().parent
        candidates.append(exe_dir / "vendor" / "exiftool" / "exiftool.exe")
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            candidates.append(Path(meipass) / "vendor" / "exiftool" / "exiftool.exe")

    # 2. Local dev checkout
    if repo_root is None:
        # src/exiftool_wrapper/core/exiftool_locator.py -> repo root is 4 parents up
        repo_root = Path(__file__).resolve().parents[3]
    candidates.append(repo_root / "vendor" / "exiftool" / "exiftool.exe")

    for candidate in candidates:
        if candidate.is_file():
            return candidate

    # 3. System PATH fallback (Linux/macOS dev & CI, or Windows with global exiftool)
    which_path = shutil.which("exiftool")
    if which_path:
        return Path(which_path)

    return None
