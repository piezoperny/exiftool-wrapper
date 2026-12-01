$ErrorActionPreference = "Stop"

python -m pip install --upgrade pip
pip install -r requirements-dev.txt
pip install -e . --no-deps

python scripts/fetch_exiftool.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
pyinstaller --noconfirm packaging/exiftool_wrapper.spec
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "Build complete: dist\ExifToolWrapper\ExifToolWrapper.exe"
