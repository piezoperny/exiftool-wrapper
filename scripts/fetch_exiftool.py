"""Download and extract the official Windows 64-bit ExifTool standalone release."""

from __future__ import annotations

import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
VENDOR_DIR = REPO_ROOT / "vendor" / "exiftool"
VERSION_URL = "https://exiftool.org/ver.txt"


def main() -> None:
    with urllib.request.urlopen(VERSION_URL, timeout=30) as resp:
        version = resp.read().decode("utf-8").strip()

    urls = [
        f"https://exiftool.org/exiftool-{version}_64.zip",
        f"https://sourceforge.net/projects/exiftool/files/exiftool-{version}_64.zip/download",
    ]

    with tempfile.TemporaryDirectory() as tmp:
        zip_path = Path(tmp) / "exiftool.zip"
        last_err: Exception | None = None
        for zip_url in urls:
            print(f"Downloading ExifTool {version} from {zip_url}...")
            try:
                urllib.request.urlretrieve(zip_url, zip_path)
                break
            except Exception as exc:
                last_err = exc
        else:
            raise RuntimeError(f"Failed to download ExifTool {version}: {last_err}")

        extract_dir = Path(tmp) / "extracted"
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(extract_dir)

        # Find extracted folder (e.g. exiftool-12.99_64/)
        roots = [p for p in extract_dir.iterdir() if p.is_dir()]
        src_root = roots[0] if len(roots) == 1 else extract_dir

        if VENDOR_DIR.exists():
            shutil.rmtree(VENDOR_DIR)
        VENDOR_DIR.mkdir(parents=True, exist_ok=True)

        exe_k = src_root / "exiftool(-k).exe"
        exe_plain = src_root / "exiftool.exe"
        if exe_k.is_file():
            shutil.copy2(exe_k, VENDOR_DIR / "exiftool.exe")
        elif exe_plain.is_file():
            shutil.copy2(exe_plain, VENDOR_DIR / "exiftool.exe")
        else:
            raise FileNotFoundError("Could not find exiftool(-k).exe or exiftool.exe in archive.")

        exiftool_files = src_root / "exiftool_files"
        if exiftool_files.is_dir():
            shutil.copytree(exiftool_files, VENDOR_DIR / "exiftool_files")

    print(f"ExifTool {version} ready at {VENDOR_DIR}")


if __name__ == "__main__":
    main()
