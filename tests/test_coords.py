import math
import pytest

from exiftool_wrapper.core.coords import (
    parse_google_maps_coords,
    radius_deltas_degrees,
    validate_coords,
)


def test_parse_two_coords():
    lat, lon, alt = parse_google_maps_coords("45.5856972, 8.9486411")
    assert lat == pytest.approx(45.5856972)
    assert lon == pytest.approx(8.9486411)
    assert alt is None


def test_parse_three_coords_with_negative():
    lat, lon, alt = parse_google_maps_coords("39.475400, -0.322100, 162")
    assert lat == pytest.approx(39.4754)
    assert lon == pytest.approx(-0.3221)
    assert alt == pytest.approx(162.0)


def test_parse_invalid_raises():
    with pytest.raises(ValueError):
        parse_google_maps_coords("")
    with pytest.raises(ValueError):
        parse_google_maps_coords("45.0")
    with pytest.raises(ValueError):
        validate_coords(95.0, 10.0)
    with pytest.raises(ValueError):
        validate_coords(45.0, 200.0)


def test_radius_deltas_degrees():
    dlat, dlon = radius_deltas_degrees(45.934, 500.0)
    assert dlat == pytest.approx(500.0 / 111320.0)
    assert dlon > dlat  # at 45 deg, lon degree is shorter than lat degree
    assert dlon == pytest.approx(500.0 / (111320.0 * math.cos(math.radians(45.934))))
