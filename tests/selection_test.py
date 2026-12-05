# noqa: CPY001

from collections.abc import Callable

from DailyBriefing.item import Item
from DailyBriefing.profile import Category, Profile
from DailyBriefing.selection import SelectItems
from DailyBriefing.settings import Settings


# ----------------------------------------------------------------------
def _CreateProfile(daily_limit_minutes: int | None = None) -> Profile:
    return Profile(
        categories=(Category(name="News", allotment_minutes=10),),
        daily_limit_minutes=daily_limit_minutes,
    )


# ----------------------------------------------------------------------
def _Select(scores: dict[Item, float], daily_limit_minutes: int | None = None) -> list[str]:
    profile = _CreateProfile(daily_limit_minutes)

    return [item.title for item in SelectItems(scores, profile, Settings(daily_limit_minutes=10))]


# ----------------------------------------------------------------------
def _CreateScores(make_item: Callable[..., Item], *entries: tuple[str, int, float]) -> dict[Item, float]:
    return {
        make_item(title=title, reading_minutes=reading_minutes): score
        for title, reading_minutes, score in entries
    }


# ----------------------------------------------------------------------
def test_HighestScoringFirst(make_item: Callable[..., Item]):
    scores = _CreateScores(make_item, ("Low", 1, 0.2), ("High", 1, 0.9), ("Middle", 1, 0.5))

    assert _Select(scores) == ["High", "Middle", "Low"]


# ----------------------------------------------------------------------
def test_EqualScoresKeepFoundOrder(make_item: Callable[..., Item]):
    scores = _CreateScores(make_item, ("First", 1, 0.5), ("Second", 1, 0.5))

    assert _Select(scores) == ["First", "Second"]


# ----------------------------------------------------------------------
def test_ConfiguredLimitWhenProfileSetsNone(make_item: Callable[..., Item]):
    scores = _CreateScores(make_item, ("A", 6, 0.9), ("B", 4, 0.8), ("C", 1, 0.7))

    assert _Select(scores) == ["A", "B"]


# ----------------------------------------------------------------------
def test_ProfileLimitOverridesConfiguredAndLongItemsSkipped(make_item: Callable[..., Item]):
    scores = _CreateScores(make_item, ("A", 6, 0.9), ("B", 4, 0.8), ("C", 1, 0.7))

    assert _Select(scores, daily_limit_minutes=7) == ["A", "C"]
