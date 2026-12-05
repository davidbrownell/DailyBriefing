# noqa: CPY001

"""Scorer returning configured scores, standing in for AI-based scoring in tests (US-N4 AC1)."""

lazy from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field

lazy from DailyBriefing.item import Item
from DailyBriefing.loadable import Loadable
from DailyBriefing.plugin import hookimpl


# ----------------------------------------------------------------------
@dataclass(frozen=True, kw_only=True)
class Settings(Loadable):
    """The fixture scorer's configuration section."""

    score: float = 0.5
    """Score of items whose summary is not in `scores`."""

    scores: Mapping[str, float] = field(default_factory=dict)
    """Scores by item summary, so that tests can control which items are selected."""

    # ----------------------------------------------------------------------
    def __post_init__(self) -> None:
        _ValidateScore("Fixture score", self.score)

        if not isinstance(self.scores, Mapping):
            msg = f"Fixture scores must be a mapping, not {self.scores!r}."
            raise TypeError(msg)

        for summary, score in self.scores.items():
            _ValidateScore(f"Fixture score for {summary!r}", score)


# ----------------------------------------------------------------------
@hookimpl
def CheckAvailability() -> None:
    """Report availability; always available, because it uses nothing outside the process."""


# ----------------------------------------------------------------------
@hookimpl
def DeclareSettings() -> type[Loadable]:
    """Return the settings type."""

    return Settings


# ----------------------------------------------------------------------
@hookimpl
def ScoreItems(items: Sequence[Item], settings: Settings) -> list[float]:
    """Return each item's configured score."""

    return [settings.scores.get(item.summary, settings.score) for item in items]


# ----------------------------------------------------------------------
# ----------------------------------------------------------------------
# ----------------------------------------------------------------------
def _ValidateScore(description: str, value: object) -> None:
    # Booleans are integers, but a boolean score is a configuration mistake.
    if isinstance(value, bool) or not isinstance(value, int | float):
        msg = f"{description} must be a number, not {value!r}."
        raise TypeError(msg)

    # Written so that NaN, which fails every comparison, is rejected.
    if not 0 <= value <= 1:
        msg = f"{description} must be from 0 to 1, not {value}."
        raise ValueError(msg)
