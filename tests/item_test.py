# noqa: CPY001

from collections.abc import Callable
from datetime import UTC, datetime

import pytest

from DailyBriefing.item import Item


# Typed loosely so that tests can pass values of the wrong type to the runtime validation.
_UncheckedItem: Callable[..., Item] = Item


# ----------------------------------------------------------------------
def _CreateItem(**kwargs: object) -> Item:
    return _UncheckedItem(
        **(
            {
                "title": "Storm Update",
                "summary": "Rain is coming.",
                "url": "https://example.com/storm",
                "published": datetime(2026, 12, 5, 7, 30, tzinfo=UTC),
                "content": "Rain arrives tonight.",
                "media_type": "text/plain",
                "reading_minutes": 1,
            }
            | kwargs
        )
    )


# ----------------------------------------------------------------------
def test_Defaults():
    assert _CreateItem().author is None


# ----------------------------------------------------------------------
def test_ValidItem():
    published = datetime(2026, 12, 4, 18, 0, tzinfo=UTC)

    item = Item(
        title="Seahawks Win",
        summary="The Seahawks won.",
        url="http://example.com/seahawks",
        published=published,
        content=b"%PDF-1.7",
        media_type="application/pdf",
        reading_minutes=4,
        author="Pat Writer",
    )

    assert (
        item.title,
        item.summary,
        item.url,
        item.published,
        item.content,
        item.media_type,
        item.reading_minutes,
        item.author,
    ) == (
        "Seahawks Win",
        "The Seahawks won.",
        "http://example.com/seahawks",
        published,
        b"%PDF-1.7",
        "application/pdf",
        4,
        "Pat Writer",
    )


# ----------------------------------------------------------------------
@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"title": 1}, "Item title must be a string, not 1."),
        ({"summary": None}, "Item 'Storm Update': summary must be a string, not None."),
        ({"url": None}, "Item 'Storm Update': url must be a string, not None."),
        (
            {"published": "2026-12-05"},
            "Item 'Storm Update': published must be a datetime, not '2026-12-05'.",
        ),
        ({"content": None}, "Item 'Storm Update': content must be a string or bytes, not None."),
        ({"media_type": None}, "Item 'Storm Update': media type must be a string, not None."),
        ({"reading_minutes": True}, "Item 'Storm Update': reading minutes must be an integer, not True."),
        ({"author": 7}, "Item 'Storm Update': author must be a string, not 7."),
    ],
)
def test_InvalidType(kwargs: dict[str, object], message: str):
    with pytest.raises(TypeError) as ex:
        _CreateItem(**kwargs)

    assert str(ex.value) == message


# ----------------------------------------------------------------------
@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"title": " "}, "Item title must not be empty."),
        ({"summary": ""}, "Item 'Storm Update': summary must not be empty."),
        (
            {"url": "ftp://example.com/storm"},
            "Item 'Storm Update': url must be an absolute http or https URL, not 'ftp://example.com/storm'.",
        ),
        (
            {"url": "/storm"},
            "Item 'Storm Update': url must be an absolute http or https URL, not '/storm'.",
        ),
        (
            {"url": "https:///storm"},
            "Item 'Storm Update': url must be an absolute http or https URL, not 'https:///storm'.",
        ),
        (
            {"url": " https://example.com/storm"},
            "Item 'Storm Update': url must be an absolute http or https URL, not ' https://example.com/storm'.",
        ),
        (
            {"url": "https://exa\nmple.com/storm"},
            "Item 'Storm Update': url must be an absolute http or https URL, not 'https://exa\\nmple.com/storm'.",
        ),
        (
            {"published": datetime(2026, 12, 5, 7, 30)},
            "Item 'Storm Update': published must include a timezone.",
        ),
        ({"content": " \n "}, "Item 'Storm Update': content must not be empty."),
        ({"content": b""}, "Item 'Storm Update': content must not be empty."),
        ({"media_type": ""}, "Item 'Storm Update': media type must not be empty."),
        ({"reading_minutes": 0}, "Item 'Storm Update': reading minutes must be at least 1 minute, not 0."),
        ({"author": ""}, "Item 'Storm Update': author must not be empty."),
    ],
)
def test_InvalidValue(kwargs: dict[str, object], message: str):
    with pytest.raises(ValueError) as ex:
        _CreateItem(**kwargs)

    assert str(ex.value) == message
