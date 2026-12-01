from pathlib import Path
import pytest

from exiftool_wrapper.core.command_builder import build_steps, format_command_preview
from exiftool_wrapper.core.models import (
    CustomArgsSpec,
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


def test_dates_from_filename_both_scope(tmp_path: Path):
    opts = RunOptions(folder=tmp_path, media_scope=MediaScope.BOTH)
    spec = DatesFromFilenameSpec(
        photo_tags=("CreateDate", "DateTimeOriginal"),
        video_tags=("AllDates",),
        quicktime_utc=True,
    )
    steps = build_steps(spec, opts)
    assert len(steps) == 2
    assert "-CreateDate<filename" in steps[0].args
    assert "-DateTimeOriginal<filename" in steps[0].args
    assert "-overwrite_original" in steps[0].args
    assert "-api" in steps[1].args and "QuickTimeUTC" in steps[1].args
    assert "-AllDates<filename" in steps[1].args


def test_rename_portfolio_mode(tmp_path: Path):
    opts = RunOptions(folder=tmp_path, keep_backups=True, include_subfolders=True)
    steps = build_steps(RenameFilesSpec(mode="portfolio", avoid_collisions=True), opts)
    assert len(steps) == 1
    assert "-d" in steps[0].args
    assert "%Y%m%d_%H%M%S%%-c" in steps[0].args
    assert "-r" in steps[0].args
    assert "-overwrite_original" not in steps[0].args


def test_set_randomize_date_modes(tmp_path: Path):
    opts = RunOptions(folder=tmp_path, media_scope=MediaScope.PHOTOS)
    s1 = build_steps(
        SetRandomizeDateSpec(mode="fixed", date_str="2004:05:14", time_str="0:0:0"), opts
    )
    assert "-CreateDate=2004:05:14 0:0:0" in s1[0].args

    s2 = build_steps(SetRandomizeDateSpec(mode="random_offset", max_days=100), opts)
    assert any(a.startswith("-CreateDate+<${Filename;") for a in s2[0].args)

    s3 = build_steps(
        SetRandomizeDateSpec(mode="random_time_on_date", date_str="2026:02:25", hour=18), opts
    )
    assert any("sprintf('%02d:%02d'" in a for a in s3[0].args)


def test_gps_fixed_and_randomize(tmp_path: Path):
    opts = RunOptions(folder=tmp_path, media_scope=MediaScope.BOTH)
    steps = build_steps(GpsFixedSpec(45.585, 8.949, 193.0), opts)
    assert len(steps) == 2
    assert "-GPSLatitude*=45.585" in steps[0].args
    assert "-GPSAltitude*=193.0" in steps[0].args
    assert "-GPSCoordinates=45.585, 8.949, 193.0" in steps[1].args

    rsteps = build_steps(GpsRandomizeSpec(45.934, 9.531, 1642.0, 500.0), opts)
    assert len(rsteps) == 2
    assert any(a.startswith("-GPSLatitude*<") for a in rsteps[0].args)
    assert any(a.startswith("-GPSCoordinates<") for a in rsteps[1].args)


def test_rotate_wipe_custom(tmp_path: Path):
    opts = RunOptions(folder=tmp_path)
    rot = build_steps(RotateImagesSpec(8), opts)
    assert "-Orientation=8" in rot[0].args and "-n" in rot[0].args

    wipe = build_steps(WipeMetadataSpec(), opts)
    assert "-all=" in wipe[0].args

    custom = build_steps(CustomArgsSpec('-Artist="Marco" -Copyright="2026"'), opts)
    assert "-Artist=Marco" in custom[0].args
    assert "-Copyright=2026" in custom[0].args

    with pytest.raises(ValueError):
        build_steps(CustomArgsSpec("   "), opts)


def test_format_command_preview(tmp_path: Path):
    opts = RunOptions(folder=tmp_path)
    steps = build_steps(WipeMetadataSpec(), opts)
    preview = format_command_preview(Path("/usr/bin/exiftool"), steps)
    assert "/usr/bin/exiftool" in preview
    assert "-all=" in preview
