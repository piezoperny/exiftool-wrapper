# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path
from PyInstaller.utils.hooks import collect_data_files

repo_root = Path(SPECPATH).resolve().parent
vendor_exiftool = repo_root / "vendor" / "exiftool"

datas = collect_data_files("customtkinter")
if vendor_exiftool.is_dir():
    datas.append((str(vendor_exiftool), "vendor/exiftool"))

a = Analysis(
    [str(repo_root / "src" / "exiftool_wrapper" / "main.py")],
    pathex=[str(repo_root / "src")],
    binaries=[],
    datas=datas,
    hiddenimports=["customtkinter"],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="ExifToolWrapper",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="ExifToolWrapper",
)
