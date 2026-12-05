# noqa: CPY001

from collections.abc import Callable
from datetime import UTC, date, datetime

import pytest

from DailyBriefing.digest import Digest, Section
from DailyBriefing.item import Item


# Typed loosely so that tests can pass values of the wrong type to the runtime validation.
_UncheckedSection: Callable[..., Section] = Section
_UncheckedDigest: Callable[..., Digest] = Digest

_DATE = date(2026, 12, 5)


# ----------------------------------------------------------------------
def test_ReadingMinutes(make_item: Callable[..., Item]):
    weather = Section(title="Weather", items=[make_item(reading_minutes=2), make_item(reading_minutes=3)])
    traffic = Section(title="Traffic", items=[make_item(reading_minutes=4)])

    digest = Digest(date=_DATE, sections=[weather, traffic])

    assert (weather.reading_minutes, traffic.reading_minutes, digest.reading_minutes) == (5, 4, 9)
    assert digest.sections == (weather, traffic)


# ----------------------------------------------------------------------
def test_EmptyDigest():
    assert Digest(date=_DATE, sections=[]).reading_minutes == 0


# ----------------------------------------------------------------------
@pytest.mark.parametrize(
    ("create", "error_type", "message"),
    [
        (lambda: _UncheckedSection(title="", items=[]), ValueError, "Section title must not be empty."),
        (
            lambda: _UncheckedSection(title="Weather", items="Item"),
            TypeError,
            "Section 'Weather': items must be a list or tuple, not 'Item'.",
        ),
        (
            lambda: Section(title="Weather", items=[]),
            ValueError,
            "Section 'Weather' must contain at least one item.",
        ),
        (
            lambda: Digest(date=datetime(2026, 12, 5, tzinfo=UTC), sections=[]),
            TypeError,
            "Digest date must be a date, not datetime.datetime(2026, 12, 5, 0, 0, tzinfo=datetime.timezone.utc).",
        ),
        (
            lambda: _UncheckedDigest(date=_DATE, sections=None),
            TypeError,
            "Digest sections must be a list or tuple, not None.",
        ),
    ],
)
def test_Invalid(create: Callable[[], object], error_type: type[Exception], message: str):
    with pytest.raises(error_type) as ex:
        create()

    assert str(ex.value) == message
