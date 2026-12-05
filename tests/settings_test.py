# noqa: CPY001

import textwrap

from dataclasses import asdict
from pathlib import Path

import pytest

from DailyBriefing.settings import Settings


# ----------------------------------------------------------------------
@pytest.fixture
def settings_file(tmp_path: Path) -> Path:
    return tmp_path / "settings.toml"


# ----------------------------------------------------------------------
def _Load(path: Path, content: str) -> Settings:
    path.write_text(textwrap.dedent(content), encoding="utf-8")
    return Settings.Load(path)


# ----------------------------------------------------------------------
def _LoadError(path: Path, content: str, error_type: type[Exception] = ValueError) -> str:
    with pytest.raises(error_type) as ex:
        _Load(path, content)

    return str(ex.value)


# ----------------------------------------------------------------------
def test_Defaults():
    assert asdict(Settings()) == {
        "daily_limit_minutes": 60,
        "daily_limit_tolerance_percent": 5,
        "digest_retention_days": 365,
        "action_mark_validity_days": 30,
        "state_lock_timeout_seconds": 30,
    }


# ----------------------------------------------------------------------
def test_MissingFile(settings_file: Path):
    with pytest.raises(FileNotFoundError) as ex:
        Settings.Load(settings_file)

    assert str(ex.value) == f"'{settings_file}' does not exist."


# ----------------------------------------------------------------------
def test_PathIsNotAFile(settings_file: Path):
    settings_file.mkdir()

    with pytest.raises(FileNotFoundError) as ex:
        Settings.Load(settings_file)

    assert str(ex.value) == f"'{settings_file}' is not a file."


# ----------------------------------------------------------------------
@pytest.mark.parametrize(
    ("filename", "content"),
    [
        (
            "settings.toml",
            """\
            daily_limit_minutes = 90
            daily_limit_tolerance_percent = 0
            """,
        ),
        (
            "settings.yaml",
            """\
            daily_limit_minutes: 90
            daily_limit_tolerance_percent: 0
            """,
        ),
        (
            "settings.YML",
            """\
            daily_limit_minutes: 90
            daily_limit_tolerance_percent: 0
            """,
        ),
        ("settings.json", '{"daily_limit_minutes": 90, "daily_limit_tolerance_percent": 0}'),
    ],
    ids=["toml", "yaml", "yml", "json"],
)
def test_FileOverridesOnlyTheSettingsItContains(tmp_path: Path, filename: str, content: str):
    assert _Load(tmp_path / filename, content) == Settings(
        daily_limit_minutes=90, daily_limit_tolerance_percent=0
    )


# ----------------------------------------------------------------------
def test_EmptyYamlUsesDefaults(tmp_path: Path):
    assert _Load(tmp_path / "settings.yaml", "") == Settings()


# ----------------------------------------------------------------------
def test_UnsupportedExtension(tmp_path: Path):
    path = tmp_path / "settings.ini"

    with pytest.raises(ValueError) as ex:
        Settings.Load(path)

    assert str(ex.value) == f"'{path}' must have one of these extensions: .toml, .yaml, .yml, .json."


# ----------------------------------------------------------------------
@pytest.mark.parametrize(
    ("filename", "content", "error"),
    [
        ("settings.toml", "daily_limit_minutes = \n", "Invalid value (at line 1, column 23)"),
        (
            "settings.yaml",
            "a: b: c",
            textwrap.dedent(
                """\
                mapping values are not allowed here
                  in "<unicode string>", line 1, column 5:
                    a: b: c
                        ^""",
            ),
        ),
        ("settings.json", '{"a": }', "Expecting value: line 1 column 7 (char 6)"),
    ],
    ids=["toml", "yaml", "json"],
)
def test_InvalidContent(tmp_path: Path, filename: str, content: str, error: str):
    path = tmp_path / filename

    assert _LoadError(path, content) == f"'{path}' could not be parsed: {error}"


# ----------------------------------------------------------------------
def test_InvalidEncoding(settings_file: Path):
    settings_file.write_bytes(b"\xff")

    with pytest.raises(ValueError) as ex:
        Settings.Load(settings_file)

    assert (
        str(ex.value)
        == f"'{settings_file}' could not be parsed: 'utf-8' codec can't decode byte 0xff in position 0: invalid start byte"
    )


# ----------------------------------------------------------------------
def test_NonMappingContent(tmp_path: Path):
    path = tmp_path / "settings.json"

    assert (
        _LoadError(path, "[90]", TypeError) == f"'{path}' must contain a mapping of setting names to values."
    )


# ----------------------------------------------------------------------
def test_UnknownSettings(settings_file: Path):
    assert (
        _LoadError(
            settings_file,
            """\
            speed = 1
            daily_limit = 2
            """,
        )
        == f"'{settings_file}' contains unknown settings: daily_limit, speed."
    )


# ----------------------------------------------------------------------
def test_UnknownNonStringSettings(tmp_path: Path):
    path = tmp_path / "settings.yaml"

    assert _LoadError(path, "1: 2\nspeed: 3\n") == f"'{path}' contains unknown settings: 1, speed."


# ----------------------------------------------------------------------
def test_NonIntegerValue(settings_file: Path):
    assert (
        _LoadError(settings_file, "digest_retention_days = true\n", TypeError)
        == f"'{settings_file}': 'digest_retention_days' must be an integer, not True."
    )


# ----------------------------------------------------------------------
@pytest.mark.parametrize(
    ("name", "minimum"),
    [
        ("daily_limit_minutes", 1),
        ("daily_limit_tolerance_percent", 0),
        ("digest_retention_days", 1),
        ("action_mark_validity_days", 1),
        ("state_lock_timeout_seconds", 1),
    ],
)
def test_ValueBelowMinimum(name: str, minimum: int):
    with pytest.raises(ValueError) as ex:
        Settings(**{name: minimum - 1})

    assert str(ex.value) == f"'{name}' must be at least {minimum}, not {minimum - 1}."
