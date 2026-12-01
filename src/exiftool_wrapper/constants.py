"""Application-wide constants and default media extensions."""

APP_NAME = "ExifTool Fast Wrapper"
APP_VERSION = "0.1.0"

PHOTO_EXTENSIONS: tuple[str, ...] = (
    "jpg",
    "jpeg",
    "png",
    "tif",
    "tiff",
    "heic",
    "heif",
    "webp",
    "dng",
    "cr2",
    "cr3",
    "nef",
    "arw",
    "raf",
    "orf",
    "rw2",
)

VIDEO_EXTENSIONS: tuple[str, ...] = (
    "mp4",
    "mov",
    "m4v",
    "avi",
    "mkv",
    "3gp",
    "mts",
    "m2ts",
    "webm",
)

PHOTO_DATE_TAGS: tuple[str, ...] = (
    "AllDates",
    "CreateDate",
    "FileCreateDate",
    "DateTimeOriginal",
)

VIDEO_DATE_TAGS: tuple[str, ...] = (
    "AllDates",
    "CreateDate",
    "FileCreateDate",
    "DateTimeOriginal",
    "ModifyDate",
    "TrackCreateDate",
    "TrackModifyDate",
    "MediaCreateDate",
    "MediaModifyDate",
)

ORIENTATION_CHOICES: dict[str, int] = {
    "90° Counter-Clockwise": 8,
    "90° Clockwise": 6,
    "180°": 3,
    "Reset to Normal": 1,
}
