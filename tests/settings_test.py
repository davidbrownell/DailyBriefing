# noqa: CPY001

from dataclasses import asdict
from pathlib import Path

import pytest

from DailyBriefing.settings import Settings


# ----------------------------------------------------------------------
def test_Defaults():
    assert asdict(Settings()) == {
        "daily_limit_minutes": 60,
        "daily_limit_tolerance_percent": 5,
        "search_window_hours": 24,
        "reading_speed_words_per_minute": 238,
        "digest_retention_days": 365,
        "action_mark_validity_days": 30,
        "state_lock_timeout_seconds": 30,
    }


# ----------------------------------------------------------------------
def test_FileOverridesOnlyTheSettingsItContains(tmp_path: Path):
    path = tmp_path / "settings.toml"
    path.write_text("daily_limit_minutes = 90\ndaily_limit_tolerance_percent = 0\n", encoding="utf-8")

    assert Settings.Load(path) == Settings(daily_limit_minutes=90, daily_limit_tolerance_percent=0)


# ----------------------------------------------------------------------
def test_NonIntegerValue():
    with pytest.raises(TypeError) as ex:
        Settings(digest_retention_days=True)

    assert str(ex.value) == "'digest_retention_days' must be an integer, not True."


# ----------------------------------------------------------------------
@pytest.mark.parametrize(
    ("name", "minimum"),
    [
        ("daily_limit_minutes", 1),
        ("daily_limit_tolerance_percent", 0),
        ("search_window_hours", 1),
        ("reading_speed_words_per_minute", 1),
        ("digest_retention_days", 1),
        ("action_mark_validity_days", 1),
        ("state_lock_timeout_seconds", 1),
    ],
)
def test_ValueBelowMinimum(name: str, minimum: int):
    with pytest.raises(ValueError) as ex:
        Settings(**{name: minimum - 1})

    assert str(ex.value) == f"'{name}' must be at least {minimum}, not {minimum - 1}."
