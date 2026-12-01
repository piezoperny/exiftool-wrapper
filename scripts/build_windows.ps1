$ErrorActionPreference = "Stop"

python -m pip install --upgrade pip
pip install -r requirements-dev.txt
pip install -e . --no-deps

python scripts/fetch_exiftool.py
pyinstaller --noconfirm packaging/exiftool_wrapper.spec

Write-Host "Build complete: dist\ExifToolWrapper\ExifToolWrapper.exe"
