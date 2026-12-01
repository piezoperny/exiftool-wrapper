from pathlib import Path

from exiftool_wrapper.core.models import AppSettings, FavoriteLocation
from exiftool_wrapper.core.storage import load_settings, save_settings


def test_storage_roundtrip(tmp_path: Path):
    cfg = tmp_path / "settings.json"
    assert load_settings(cfg) == AppSettings()

    settings = AppSettings(
        last_folder=str(tmp_path),
        favorites=[
            FavoriteLocation(
                name="Home",
                latitude=45.585,
                longitude=8.949,
                altitude=193.0,
                radius_meters=500.0,
            )
        ],
    )
    save_settings(settings, cfg)
    loaded = load_settings(cfg)
    assert loaded.last_folder == str(tmp_path)
    assert len(loaded.favorites) == 1
    assert loaded.favorites[0].name == "Home"
    assert loaded.favorites[0].altitude == 193.0
