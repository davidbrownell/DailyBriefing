# noqa: CPY001

"""Operator-tunable thresholds, limits, and defaults (US-O4)."""

import json
import tomllib

lazy from collections.abc import Callable
from dataclasses import dataclass, field, fields
lazy from pathlib import Path

import yaml


# ----------------------------------------------------------------------
def _Setting(default: int, minimum: int) -> int:
    return field(default=default, metadata={"minimum": minimum})


# ----------------------------------------------------------------------
@dataclass(frozen=True, kw_only=True)
class Settings:
    """Typed settings with defaults."""

    daily_limit_minutes: int = _Setting(60, 1)
    """Reading limit used when the profile sets none."""  # (US-F2 AC1).

    daily_limit_tolerance_percent: int = _Setting(5, 0)
    """How far a digest may exceed the daily limit."""  # (US-F2 AC2).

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

    # ----------------------------------------------------------------------
    @classmethod
    def Load(cls, path: Path) -> Settings:
        """Read settings from a TOML, YAML, or JSON file; settings it omits keep their defaults."""

        parser = _PARSERS.get(path.suffix.lower())
        if parser is None:
            msg = f"'{path}' must have one of these extensions: {', '.join(_PARSERS)}."
            raise ValueError(msg)

        if not path.is_file():
            msg = f"'{path}' is not a file." if path.exists() else f"'{path}' does not exist."
            raise FileNotFoundError(msg)

        try:
            values = parser(path.read_text(encoding="utf-8"))
        except (UnicodeDecodeError, tomllib.TOMLDecodeError, json.JSONDecodeError, yaml.YAMLError) as ex:
            msg = f"'{path}' could not be parsed: {ex}"
            raise ValueError(msg) from ex

        # An empty YAML file parses as `None`.
        if values is None:
            values = {}

        if not isinstance(values, dict):
            msg = f"'{path}' must contain a mapping of setting names to values."
            raise TypeError(msg)

        unknown = values.keys() - {setting.name for setting in fields(cls)}
        if unknown:
            msg = f"'{path}' contains unknown settings: {', '.join(sorted(map(str, unknown)))}."
            raise ValueError(msg)

        try:
            return cls(**values)
        except (TypeError, ValueError) as ex:
            msg = f"'{path}': {ex}"
            raise type(ex)(msg) from ex


# ----------------------------------------------------------------------
_PARSERS: dict[str, Callable[[str], object]] = {
    ".toml": tomllib.loads,
    ".yaml": yaml.safe_load,
    ".yml": yaml.safe_load,
    ".json": json.loads,
}
