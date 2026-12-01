# ExifTool Fast Wrapper

A fast, portable Windows GUI wrapper around **ExifTool** for batch photo and video metadata editing.

## Features
- **Embedded ExifTool**: Bundles the official Windows 64-bit `exiftool.exe` + `exiftool_files/` — no Perl or separate ExifTool installation required.
- **Smart Photo/Video Routing**: Automatically filters by photo/video extensions and applies the right flags (e.g. `-api QuickTimeUTC` and `-GPSCoordinates` for videos, `-GPSLatitude*` / `-GPSLongitude*` for photos).
- **8 Built-in Tasks**:
  1. Set Dates from Filename
  2. Rename Files from CreateDate (Standard & Portfolio format)
  3. Set or Randomize CreateDate
  4. Set Fixed GPS Coordinates (with Google Maps quick-paste & Saved Favorites)
  5. Randomize GPS Around Location (customizable radius in meters)
  6. Rotate Images (EXIF Orientation)
  7. Wipe All Metadata (`-all=`, with confirmation prompt)
  8. Custom ExifTool Arguments (escape hatch)
- **Live Command Preview** with Copy button & **Real-time Output Console** with Cancel support.

## Local Development & Tests
```bash
pip install -r requirements-dev.txt
pip install -e . --no-deps
pytest -v
```

## Building the Windows Portable Bundle
On Windows (PowerShell):
```powershell
./scripts/build_windows.ps1
```
Output: `dist\ExifToolWrapper\ExifToolWrapper.exe`
