# noqa: CPY001

"""Operator-tunable thresholds, limits, and defaults (US-O4)."""

from dataclasses import dataclass, field, fields

from DailyBriefing.loadable import Loadable


# ----------------------------------------------------------------------
def _Setting(default: int, minimum: int) -> int:
    return field(default=default, metadata={"minimum": minimum})


# ----------------------------------------------------------------------
@dataclass(frozen=True, kw_only=True)
class Settings(Loadable):
    """Typed settings with defaults."""

    daily_limit_minutes: int = _Setting(60, 1)
    """Reading limit used when the profile sets none."""  # (US-F2 AC1).

    daily_limit_tolerance_percent: int = _Setting(5, 0)
    """How far a digest may exceed the daily limit."""  # (US-F2 AC2).

    search_window_hours: int = _Setting(24, 1)
    """How far back from the build's start finders look for candidates."""

    reading_speed_words_per_minute: int = _Setting(238, 1)
    """Speed used for reading-time estimates; the default is the average adult rate for non-fiction."""  # (US-F2 AC3).

    digest_retention_days: int = _Setting(365, 1)
    """How long digests are kept."""  # (US-H5 AC1).

    action_mark_validity_days: int = _Setting(30, 1)
    """How long action marks in a digest are honored."""  # (US-J2 AC2).

    state_lock_timeout_seconds: int = _Setting(30, 1)
    """How long a run waits for another run to release the state store."""  # (US-N6).

    # ----------------------------------------------------------------------
    def __post_init__(self) -> None:
        for setting in fields(self):
            value = getattr(self, setting.name)

            # `type(...) is int` rather than `isinstance` so that booleans are rejected.
            if type(value) is not int:
                msg = f"'{setting.name}' must be an integer, not {value!r}."
                raise TypeError(msg)

            minimum = setting.metadata["minimum"]
            if value < minimum:
                msg = f"'{setting.name}' must be at least {minimum}, not {value}."
                raise ValueError(msg)
