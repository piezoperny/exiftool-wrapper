"""Coordinate parsing and spherical radius math."""

from __future__ import annotations

import math
import re


def parse_google_maps_coords(text: str) -> tuple[float, float, float | None]:
    """Parse pasted coordinate strings like '45.5856972, 8.9486411' or '47.502, 19.035, 162'."""
    cleaned = text.strip()
    if not cleaned:
        raise ValueError("Coordinate string is empty.")

    parts = [p.strip() for p in re.split(r"[\s,;]+", cleaned) if p.strip()]
    # If comma-separated, re.split on commas first to preserve negative signs cleanly
    if "," in cleaned:
        parts = [p.strip() for p in cleaned.split(",") if p.strip()]

    if len(parts) not in (2, 3):
        raise ValueError(
            "Expected 2 or 3 numbers (lat, lon[, alt]), e.g. '45.5856, 8.9486' or '47.502, 19.035, 162'."
        )

    lat = float(parts[0])
    lon = float(parts[1])
    alt = float(parts[2]) if len(parts) == 3 else None

    validate_coords(lat, lon)
    return lat, lon, alt


def validate_coords(lat: float, lon: float) -> None:
    if not (-90.0 <= lat <= 90.0):
        raise ValueError(f"Latitude {lat} must be between -90 and 90.")
    if not (-180.0 <= lon <= 180.0):
        raise ValueError(f"Longitude {lon} must be between -180 and 180.")


def radius_deltas_degrees(lat: float, radius_meters: float) -> tuple[float, float]:
    """Return (delta_lat_deg, delta_lon_deg) for a given radius in meters at latitude `lat`."""
    if radius_meters <= 0:
        raise ValueError("Radius must be greater than 0 meters.")
    dlat = radius_meters / 111320.0
    cos_lat = max(math.cos(math.radians(lat)), 0.01)
    dlon = radius_meters / (111320.0 * cos_lat)
    return dlat, dlon
