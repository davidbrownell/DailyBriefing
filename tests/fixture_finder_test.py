# noqa: CPY001

import textwrap

from datetime import UTC, datetime
from pathlib import Path

import pytest

from DailyBriefing.item import Item
from DailyBriefing.plugin_registry import DiscoverPlugins
from DailyBriefing.plugins import fixture_finder
from DailyBriefing.plugins.fixture_finder import FindItems, Settings
from DailyBriefing.profile import Topic


# ----------------------------------------------------------------------
_START = datetime(2026, 12, 5, tzinfo=UTC)
_END = datetime(2026, 12, 6, tzinfo=UTC)


# ----------------------------------------------------------------------
def _CreateItem(title: str, published: datetime) -> Item:
    return Item(
        title=title,
        url="https://example.com/item",
        published=published,
        content="Content.",
        media_type="text/plain",
        reading_minutes=2,
    )


# ----------------------------------------------------------------------
def _Find(tmp_path: Path, content: str, topic_name: str = "Weather") -> list[Item]:
    path = tmp_path / "fixture.yaml"
    path.write_text(textwrap.dedent(content), encoding="utf-8")

    return FindItems(Topic(name=topic_name, weight=1), _START, _END, Settings(path=str(path)))


# ----------------------------------------------------------------------
_ITEMS = """\
    topics:
      - name: weather
        items:
          - {title: Before, url: "https://example.com/item", published: 2026-12-04T23:59:59Z, content: Content., media_type: text/plain, reading_minutes: 2}
          - {title: Start, url: "https://example.com/item", published: 2026-12-05T00:00:00Z, content: Content., media_type: text/plain, reading_minutes: 2}
          - {title: End, url: "https://example.com/item", published: 2026-12-06T00:00:00Z, content: Content., media_type: text/plain, reading_minutes: 2}
      - name: Traffic
        items:
          - {title: Other Topic, url: "https://example.com/item", published: 2026-12-05T08:00:00Z, content: Content., media_type: text/plain, reading_minutes: 2}
      - name: WEATHER
        items:
          - {title: Later, url: "https://example.com/item", published: 2026-12-05T23:59:59Z, content: Content., media_type: text/plain, reading_minutes: 2}
    """


# ----------------------------------------------------------------------
def test_InstalledAndAvailable():
    registry = DiscoverPlugins()

    assert registry.manager.list_name_plugin() == [("fixture_finder", fixture_finder)]
    assert registry.failures == {}
    assert registry.CheckAvailability("fixture_finder") is None
    assert registry.manager.hook.DeclareSettings() == [Settings]


# ----------------------------------------------------------------------
def test_FindsItemsForTopicWithinWindow(tmp_path: Path):
    assert _Find(tmp_path, _ITEMS) == [
        _CreateItem("Start", _START),
        _CreateItem("Later", datetime(2026, 12, 5, 23, 59, 59, tzinfo=UTC)),
    ]


# ----------------------------------------------------------------------
def test_UnknownTopic(tmp_path: Path):
    assert _Find(tmp_path, _ITEMS, "Sports") == []


# ----------------------------------------------------------------------
@pytest.mark.parametrize(
    ("content", "message"),
    [
        ("topics: {}\n", "Fixture topics must be a list or tuple, not {}."),
        ("topics:\n  - name: 5\n    items: []\n", "Fixture topic name must be a string, not 5."),
        (
            "topics:\n  - name: Weather\n    items: none\n",
            "Fixture topic 'Weather': items must be a list or tuple, not 'none'.",
        ),
    ],
)
def test_InvalidFixture(tmp_path: Path, content: str, message: str):
    with pytest.raises(TypeError) as ex:
        _Find(tmp_path, content)

    assert str(ex.value) == f"'{tmp_path / 'fixture.yaml'}': {message}"


# ----------------------------------------------------------------------
def test_InvalidSettings():
    with pytest.raises(ValueError) as ex:
        Settings(path=" ")

    assert str(ex.value) == "Fixture path must not be empty."
