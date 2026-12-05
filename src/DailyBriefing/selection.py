# noqa: CPY001

"""Choosing which scored items make up a digest (architecture §4, Select stage)."""

lazy from collections.abc import Mapping

lazy from DailyBriefing.item import Item
lazy from DailyBriefing.profile import Profile
lazy from DailyBriefing.settings import Settings


# ----------------------------------------------------------------------
def SelectItems(
    scores: Mapping[Item, float],
    profile: Profile,
    settings: Settings,
) -> list[Item]:
    """Return the highest-scoring items whose total reading time fits the daily limit, highest first.

    An item too long for the remaining time is skipped so that shorter, lower-scoring items can still fill it.
    """

    remaining_minutes = (
        settings.daily_limit_minutes if profile.daily_limit_minutes is None else profile.daily_limit_minutes
    )  # (US-F2 AC1).
    selected: list[Item] = []

    # `sorted` is stable, so equally scored items keep the order in which they were found.
    for item in sorted(scores, key=scores.__getitem__, reverse=True):
        if item.reading_minutes <= remaining_minutes:
            selected.append(item)
            remaining_minutes -= item.reading_minutes

    return selected
