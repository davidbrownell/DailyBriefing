# noqa: CPY001

from pathlib import Path

import pytest

from DailyBriefing.plugin_registry import DiscoverPlugins
from DailyBriefing.plugins import synced_folder_target
from DailyBriefing.plugins.synced_folder_target import DeliverFiles, Settings


# ----------------------------------------------------------------------
def _Deliver(folder: Path, files: dict[str, bytes]) -> None:
    DeliverFiles(files, Settings(path=str(folder)))


# ----------------------------------------------------------------------
def test_InstalledAndAvailable():
    registry = DiscoverPlugins()

    assert registry.manager.get_plugin("synced_folder_target") is synced_folder_target
    assert registry.failures == {}
    assert registry.CheckAvailability("synced_folder_target") is None
    assert Settings in registry.manager.hook.DeclareSettings()


# ----------------------------------------------------------------------
def test_WritesFilesReplacingExisting(tmp_path: Path):
    (tmp_path / "2026-12-05.html").write_bytes(b"old")

    _Deliver(tmp_path, {"2026-12-05.html": b"new", "images/a.png": b"png"})

    assert sorted(path.relative_to(tmp_path).as_posix() for path in tmp_path.rglob("*")) == [
        "2026-12-05.html",
        "images",
        "images/a.png",
    ]
    assert (tmp_path / "2026-12-05.html").read_bytes() == b"new"
    assert (tmp_path / "images" / "a.png").read_bytes() == b"png"


# ----------------------------------------------------------------------
def test_WriteFailureRemovesTemporaryFile(tmp_path: Path):
    (tmp_path / "a.html" / "b.html").mkdir(parents=True)

    with pytest.raises(OSError):
        _Deliver(tmp_path, {"a.html": b"new"})

    assert sorted(path.relative_to(tmp_path).as_posix() for path in tmp_path.rglob("*")) == [
        "a.html",
        "a.html/b.html",
    ]


# ----------------------------------------------------------------------
def test_MissingFolder(tmp_path: Path):
    folder = tmp_path / "missing"

    with pytest.raises(FileNotFoundError) as ex:
        _Deliver(folder, {"a.html": b""})

    assert str(ex.value) == f"'{folder}' does not exist."
    assert not folder.exists()


# ----------------------------------------------------------------------
def test_FolderIsFile(tmp_path: Path):
    folder = tmp_path / "file"
    folder.write_bytes(b"")

    with pytest.raises(FileNotFoundError) as ex:
        _Deliver(folder, {"a.html": b""})

    assert str(ex.value) == f"'{folder}' is not a folder."


# ----------------------------------------------------------------------
@pytest.mark.parametrize("relative_path", ["../outside.html", ".", "images/.."])
def test_PathOutsideFolder(tmp_path: Path, relative_path: str):
    folder = tmp_path / "synced"
    folder.mkdir()

    with pytest.raises(ValueError) as ex:
        _Deliver(folder, {relative_path: b""})

    assert str(ex.value) == f"'{relative_path}' is not a file path within '{folder}'."
    assert list(tmp_path.rglob("*")) == [folder]


# ----------------------------------------------------------------------
def test_InvalidSettings():
    with pytest.raises(ValueError) as ex:
        Settings(path=" ")

    assert str(ex.value) == "Synced folder path must not be empty."
