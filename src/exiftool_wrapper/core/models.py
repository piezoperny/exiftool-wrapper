"""Data models for task specifications, run options, and execution steps."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Literal


class MediaScope(str, Enum):
    BOTH = "both"
    PHOTOS = "photos"
    VIDEOS = "videos"


@dataclass(frozen=True)
class RunOptions:
    folder: Path
    keep_backups: bool = False
    include_subfolders: bool = False
    media_scope: MediaScope = MediaScope.BOTH


@dataclass(frozen=True)
class ExecutionStep:
    label: str
    args: list[str]
    target_folder: Path


@dataclass(frozen=True)
class DatesFromFilenameSpec:
    photo_tags: tuple[str, ...] = ("AllDates",)
    video_tags: tuple[str, ...] = ("AllDates",)
    quicktime_utc: bool = True


@dataclass(frozen=True)
class RenameFilesSpec:
    mode: Literal["standard", "portfolio"] = "standard"
    avoid_collisions: bool = True


@dataclass(frozen=True)
class SetRandomizeDateSpec:
    mode: Literal["fixed", "random_offset", "random_time_on_date"] = "fixed"
    # Fixed mode
    date_str: str = "2026:01:01"
    time_str: str = "00:00:00"
    apply_all_dates: bool = False
    # Random offset mode
    max_days: int = 365
    max_hours: int = 24
    max_minutes: int = 60
    max_seconds: int = 60
    direction: Literal["+", "-"] = "+"
    # Random time on fixed date + hour
    hour: int = 18


@dataclass(frozen=True)
class GpsFixedSpec:
    latitude: float
    longitude: float
    altitude: float | None = None


@dataclass(frozen=True)
class GpsRandomizeSpec:
    latitude: float
    longitude: float
    altitude: float | None = None
    radius_meters: float = 500.0


@dataclass(frozen=True)
class RotateImagesSpec:
    orientation_value: int = 8  # 90 deg CCW


@dataclass(frozen=True)
class WipeMetadataSpec:
    pass


@dataclass(frozen=True)
class CustomArgsSpec:
    raw_args: str = ""


TaskSpec = (
    DatesFromFilenameSpec
    | RenameFilesSpec
    | SetRandomizeDateSpec
    | GpsFixedSpec
    | GpsRandomizeSpec
    | RotateImagesSpec
    | WipeMetadataSpec
    | CustomArgsSpec
)


@dataclass
class FavoriteLocation:
    name: str
    latitude: float
    longitude: float
    altitude: float | None = None
    radius_meters: float = 500.0


@dataclass
class AppSettings:
    last_folder: str = ""
    favorites: list[FavoriteLocation] = field(default_factory=list)
