"""Pure command builder converting TaskSpec + RunOptions into ExifTool ExecutionSteps."""

from __future__ import annotations

import os
import shlex
from pathlib import Path

from exiftool_wrapper.constants import PHOTO_EXTENSIONS, VIDEO_EXTENSIONS
from exiftool_wrapper.core.coords import radius_deltas_degrees, validate_coords
from exiftool_wrapper.core.models import (
    CustomArgsSpec,
    DatesFromFilenameSpec,
    ExecutionStep,
    GpsFixedSpec,
    GpsRandomizeSpec,
    MediaScope,
    RenameFilesSpec,
    RotateImagesSpec,
    RunOptions,
    SetRandomizeDateSpec,
    TaskSpec,
    WipeMetadataSpec,
)

PORTFOLIO_FILENAME_TEMPLATE = (
    "-filename<${CreateDate}-${Make;$_=lc($_)} "
    "${Model;s/^canon\\s+//i;$_=lc($_)}_${ISO}_${FNumber;s/^f\\///}_"
    "${ExposureTime;s/\\//-/g}--${GPSLatitude#;$_=sprintf('%.3f',$_)}_"
    "${GPSLongitude#;$_=sprintf('%.3f',$_)}.%e"
)


def _ext_flags(extensions: tuple[str, ...]) -> list[str]:
    flags: list[str] = []
    for ext in extensions:
        flags.extend(["-ext", ext])
    return flags


def _common_tail(
    options: RunOptions,
    *,
    extensions: tuple[str, ...] | None = None,
    include_overwrite: bool = True,
) -> list[str]:
    tail: list[str] = []
    if os.name == "nt":
        tail.extend(["-charset", "filename=UTF8"])
    if include_overwrite and not options.keep_backups:
        tail.append("-overwrite_original")
    if options.include_subfolders:
        tail.append("-r")
    if extensions:
        tail.extend(_ext_flags(extensions))
    tail.append(str(options.folder))
    return tail


def build_steps(spec: TaskSpec, options: RunOptions) -> list[ExecutionStep]:
    """Build one or two ExecutionSteps depending on task and MediaScope."""
    folder = options.folder

    if isinstance(spec, DatesFromFilenameSpec):
        steps: list[ExecutionStep] = []
        if options.media_scope in (MediaScope.BOTH, MediaScope.PHOTOS):
            if not spec.photo_tags:
                raise ValueError("Select at least one photo date tag.")
            args = [f"-{tag}<filename" for tag in spec.photo_tags]
            args.extend(_common_tail(options, extensions=PHOTO_EXTENSIONS))
            steps.append(ExecutionStep("Photos: Dates from Filename", args, folder))
        if options.media_scope in (MediaScope.BOTH, MediaScope.VIDEOS):
            if not spec.video_tags:
                raise ValueError("Select at least one video date tag.")
            args = []
            if spec.quicktime_utc:
                args.extend(["-api", "QuickTimeUTC"])
            args.extend([f"-{tag}<filename" for tag in spec.video_tags])
            args.extend(_common_tail(options, extensions=VIDEO_EXTENSIONS))
            steps.append(ExecutionStep("Videos: Dates from Filename", args, folder))
        return steps

    if isinstance(spec, RenameFilesSpec):
        if spec.mode == "portfolio":
            fmt = "%Y%m%d_%H%M%S%%-c" if spec.avoid_collisions else "%Y%m%d_%H%M%S"
            args = [
                "-d",
                fmt,
                "-c",
                "%.3f",
                PORTFOLIO_FILENAME_TEMPLATE,
            ]
            args.extend(
                _common_tail(options, extensions=PHOTO_EXTENSIONS, include_overwrite=False)
            )
            return [ExecutionStep("Photos: Portfolio Rename", args, folder)]

        fmt = "%Y%m%d_%H%M%S%%-c" if spec.avoid_collisions else "%Y%m%d_%H%M%S"
        exts: tuple[str, ...] | None = None
        if options.media_scope == MediaScope.PHOTOS:
            exts = PHOTO_EXTENSIONS
        elif options.media_scope == MediaScope.VIDEOS:
            exts = VIDEO_EXTENSIONS
        else:
            exts = PHOTO_EXTENSIONS + VIDEO_EXTENSIONS
        args = ["-d", fmt, "-filename<${CreateDate}.%e"]
        args.extend(_common_tail(options, extensions=exts, include_overwrite=False))
        return [ExecutionStep("Rename Files from CreateDate", args, folder)]

    if isinstance(spec, SetRandomizeDateSpec):
        return _build_date_steps(spec, options)

    if isinstance(spec, GpsFixedSpec):
        validate_coords(spec.latitude, spec.longitude)
        steps = []
        if options.media_scope in (MediaScope.BOTH, MediaScope.PHOTOS):
            args = [
                f"-GPSLatitude*={spec.latitude}",
                f"-GPSLongitude*={spec.longitude}",
            ]
            if spec.altitude is not None:
                args.append(f"-GPSAltitude*={spec.altitude}")
            args.extend(_common_tail(options, extensions=PHOTO_EXTENSIONS))
            steps.append(ExecutionStep("Photos: Set Fixed GPS", args, folder))
        if options.media_scope in (MediaScope.BOTH, MediaScope.VIDEOS):
            if spec.altitude is not None:
                coord_val = f"{spec.latitude}, {spec.longitude}, {spec.altitude}"
            else:
                coord_val = f"{spec.latitude}, {spec.longitude}"
            args = [f"-GPSCoordinates={coord_val}"]
            args.extend(_common_tail(options, extensions=VIDEO_EXTENSIONS))
            steps.append(ExecutionStep("Videos: Set Fixed GPS", args, folder))
        return steps

    if isinstance(spec, GpsRandomizeSpec):
        validate_coords(spec.latitude, spec.longitude)
        dlat, dlon = radius_deltas_degrees(spec.latitude, spec.radius_meters)
        lat_span = 2.0 * dlat
        lon_span = 2.0 * dlon
        steps = []
        if options.media_scope in (MediaScope.BOTH, MediaScope.PHOTOS):
            args = [
                f"-GPSLatitude*<${{FileName;$_={spec.latitude}+(rand({lat_span:.8f})-{dlat:.8f})}}",
                f"-GPSLongitude*<${{FileName;$_={spec.longitude}+(rand({lon_span:.8f})-{dlon:.8f})}}",
            ]
            if spec.altitude is not None:
                args.append(f"-GPSAltitude*={spec.altitude}")
            args.extend(_common_tail(options, extensions=PHOTO_EXTENSIONS))
            steps.append(ExecutionStep("Photos: Randomize GPS", args, folder))
        if options.media_scope in (MediaScope.BOTH, MediaScope.VIDEOS):
            alt_suffix = f", {spec.altitude}" if spec.altitude is not None else ""
            expr = (
                f"-GPSCoordinates<${{FileName;$_=sprintf('%.6f, %.6f',"
                f"{spec.latitude}+(rand({lat_span:.8f})-{dlat:.8f}),"
                f"{spec.longitude}+(rand({lon_span:.8f})-{dlon:.8f}))"
                f".'{alt_suffix}'}}"
            )
            args = [expr]
            args.extend(_common_tail(options, extensions=VIDEO_EXTENSIONS))
            steps.append(ExecutionStep("Videos: Randomize GPS", args, folder))
        return steps

    if isinstance(spec, RotateImagesSpec):
        args = [f"-Orientation={spec.orientation_value}", "-n"]
        args.extend(_common_tail(options, extensions=PHOTO_EXTENSIONS))
        return [ExecutionStep("Photos: Rotate Orientation", args, folder)]

    if isinstance(spec, WipeMetadataSpec):
        exts = _scope_extensions(options.media_scope)
        args = ["-all="]
        args.extend(_common_tail(options, extensions=exts))
        return [ExecutionStep("Wipe All Metadata", args, folder)]

    if isinstance(spec, CustomArgsSpec):
        raw = spec.raw_args.strip()
        if not raw:
            raise ValueError("Enter at least one ExifTool argument.")
        parsed = shlex.split(raw, posix=(os.name != "nt"))
        # Strip surrounding quotes on Windows if shlex(posix=False) kept them
        if os.name == "nt":
            parsed = [_strip_outer_quotes(tok) for tok in parsed]
        args = parsed + _common_tail(options, extensions=None)
        return [ExecutionStep("Custom ExifTool Command", args, folder)]

    raise TypeError(f"Unsupported task spec: {type(spec)!r}")


def _strip_outer_quotes(token: str) -> str:
    if len(token) >= 2 and token[0] == token[-1] and token[0] in ('"', "'"):
        return token[1:-1]
    return token


def _scope_extensions(scope: MediaScope) -> tuple[str, ...]:
    if scope == MediaScope.PHOTOS:
        return PHOTO_EXTENSIONS
    if scope == MediaScope.VIDEOS:
        return VIDEO_EXTENSIONS
    return PHOTO_EXTENSIONS + VIDEO_EXTENSIONS


def _build_date_steps(spec: SetRandomizeDateSpec, options: RunOptions) -> list[ExecutionStep]:
    folder = options.folder
    if spec.mode == "fixed":
        tag = "AllDates" if spec.apply_all_dates else "CreateDate"
        base_args = [f"-{tag}={spec.date_str} {spec.time_str}"]
    elif spec.mode == "random_offset":
        op = spec.direction
        expr = (
            f"-CreateDate{op}<${{Filename;$_=int(rand({spec.max_days})).' '"
            f".int(rand({spec.max_hours})).':'.int(rand({spec.max_minutes}))"
            f".':'.int(rand({spec.max_seconds}))}}"
        )
        base_args = [expr]
    elif spec.mode == "random_time_on_date":
        hh = f"{spec.hour:02d}"
        expr = (
            f"-CreateDate<${{Filename;$_='{spec.date_str} {hh}:'"
            f".sprintf('%02d:%02d',int(rand(60)),int(rand(60)))}}"
        )
        base_args = [expr]
    else:
        raise ValueError(f"Unknown date mode: {spec.mode}")

    steps: list[ExecutionStep] = []
    if options.media_scope in (MediaScope.BOTH, MediaScope.PHOTOS):
        args = list(base_args) + _common_tail(options, extensions=PHOTO_EXTENSIONS)
        steps.append(ExecutionStep("Photos: Set/Randomize Date", args, folder))
    if options.media_scope in (MediaScope.BOTH, MediaScope.VIDEOS):
        args = ["-api", "QuickTimeUTC"] + list(base_args) + _common_tail(
            options, extensions=VIDEO_EXTENSIONS
        )
        steps.append(ExecutionStep("Videos: Set/Randomize Date", args, folder))
    return steps


def format_command_preview(exiftool_path: Path | None, steps: list[ExecutionStep]) -> str:
    """Format ExecutionSteps into a human-readable command preview string."""
    exe = str(exiftool_path) if exiftool_path else "exiftool"
    lines: list[str] = []
    for idx, step in enumerate(steps, start=1):
        prefix = f"# Step {idx}: {step.label}\n" if len(steps) > 1 else ""
        cmd_str = " ".join(_quote_arg(a) for a in [exe, *step.args])
        lines.append(f"{prefix}{cmd_str}")
    return "\n\n".join(lines)


def _quote_arg(arg: str) -> str:
    if any(ch in arg for ch in (" ", '"', "$", "<", ">", ";", "&", "|")):
        escaped = arg.replace('"', '\\"')
        return f'"{escaped}"'
    return arg
