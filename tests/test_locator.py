from pathlib import Path

from exiftool_wrapper.core.exiftool_locator import find_exiftool


def test_locator_prefers_vendor_exiftool(tmp_path: Path):
    vendor_exe = tmp_path / "vendor" / "exiftool" / "exiftool.exe"
    vendor_exe.parent.mkdir(parents=True)
    vendor_exe.write_bytes(b"fake")

    found = find_exiftool(repo_root=tmp_path)
    assert found == vendor_exe
