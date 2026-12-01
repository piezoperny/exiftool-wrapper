import json
import shutil
import subprocess
from pathlib import Path
import pytest

from exiftool_wrapper.core.command_builder import build_steps
from exiftool_wrapper.core.models import (
    DatesFromFilenameSpec,
    GpsFixedSpec,
    GpsRandomizeSpec,
    MediaScope,
    RenameFilesSpec,
    RotateImagesSpec,
    RunOptions,
    SetRandomizeDateSpec,
    WipeMetadataSpec,
)

# Minimal valid 1x1 JPEG
TINY_JPEG = bytes.fromhex(
    "ffd8ffe000104a46494600010101004800480000ffdb004300030202030202030303030403030405"
    "0805050404050a070706080c0a0c0c0b0a0b0b0d0e12100d0e110e0b0b1016101113141515150c0f"
    "171816141812141514ffc0000b080001000101011100ffc400140001000000000000000000000000"
    "00000009ffc40014100100000000000000000000000000000000ffda0008010100003f00d2cf20ffd9"
)

EXIFTOOL = shutil.which("exiftool")
pytestmark = pytest.mark.skipif(EXIFTOOL is None, reason="exiftool not installed on PATH")


def _run_steps(steps):
    assert EXIFTOOL is not None
    for step in steps:
        res = subprocess.run([EXIFTOOL, *step.args], capture_output=True, text=True)
        assert res.returncode == 0, f"ExifTool failed: {res.stdout}\n{res.stderr}"


def _read_tags(file_path: Path) -> dict:
    assert EXIFTOOL is not None
    res = subprocess.run([EXIFTOOL, "-j", "-n", str(file_path)], capture_output=True, text=True, check=True)
    return json.loads(res.stdout)[0]


def test_integration_dates_from_filename_and_rename(tmp_path: Path):
    img = tmp_path / "20240514_123045.jpg"
    img.write_bytes(TINY_JPEG)

    opts = RunOptions(folder=tmp_path, media_scope=MediaScope.PHOTOS)
    steps = build_steps(DatesFromFilenameSpec(photo_tags=("CreateDate",)), opts)
    _run_steps(steps)

    tags = _read_tags(img)
    assert tags["CreateDate"] == "2024:05:14 12:30:45"

    # Now rename back from CreateDate
    img2 = tmp_path / "temp_name.jpg"
    img.rename(img2)
    rsteps = build_steps(RenameFilesSpec(mode="standard", avoid_collisions=False), opts)
    _run_steps(rsteps)
    assert (tmp_path / "20240514_123045.jpg").is_file()


def test_integration_fixed_and_random_dates(tmp_path: Path):
    img1 = tmp_path / "a.jpg"
    img2 = tmp_path / "b.jpg"
    img1.write_bytes(TINY_JPEG)
    img2.write_bytes(TINY_JPEG)

    opts = RunOptions(folder=tmp_path, media_scope=MediaScope.PHOTOS)
    _run_steps(
        build_steps(
            SetRandomizeDateSpec(mode="fixed", date_str="2004:05:14", time_str="00:00:00"),
            opts,
        )
    )
    assert _read_tags(img1)["CreateDate"] == "2004:05:14 00:00:00"

    _run_steps(
        build_steps(
            SetRandomizeDateSpec(mode="random_time_on_date", date_str="2026:02:25", hour=18),
            opts,
        )
    )
    assert _read_tags(img1)["CreateDate"].startswith("2026:02:25 18:")
    assert _read_tags(img2)["CreateDate"].startswith("2026:02:25 18:")


def test_integration_gps_fixed_and_random(tmp_path: Path):
    img = tmp_path / "gps.jpg"
    img.write_bytes(TINY_JPEG)

    opts = RunOptions(folder=tmp_path, media_scope=MediaScope.PHOTOS)
    _run_steps(build_steps(GpsFixedSpec(45.585, 8.949, 193.0), opts))
    tags = _read_tags(img)
    assert tags["GPSLatitude"] == pytest.approx(45.585, abs=1e-4)
    assert tags["GPSLongitude"] == pytest.approx(8.949, abs=1e-4)

    _run_steps(build_steps(GpsRandomizeSpec(45.934, 9.531, 1642.0, 500.0), opts))
    rtags = _read_tags(img)
    assert abs(rtags["GPSLatitude"] - 45.934) <= 0.01
    assert abs(rtags["GPSLongitude"] - 9.531) <= 0.015


def test_integration_rotate_and_wipe_and_backup_toggle(tmp_path: Path):
    img = tmp_path / "rot.jpg"
    img.write_bytes(TINY_JPEG)

    opts_no_backup = RunOptions(folder=tmp_path, keep_backups=False, media_scope=MediaScope.PHOTOS)
    _run_steps(build_steps(RotateImagesSpec(8), opts_no_backup))
    assert _read_tags(img)["Orientation"] == 8
    assert not (tmp_path / "rot.jpg_original").exists()

    opts_backup = RunOptions(folder=tmp_path, keep_backups=True, media_scope=MediaScope.PHOTOS)
    _run_steps(build_steps(WipeMetadataSpec(), opts_backup))
    assert "Orientation" not in _read_tags(img)
    assert (tmp_path / "rot.jpg_original").exists()
