# noqa: CPY001

import math

from datetime import UTC, datetime

import pytest

from DailyBriefing.item import Item
from DailyBriefing.plugin_registry import DiscoverPlugins
from DailyBriefing.plugins import fixture_scorer
from DailyBriefing.plugins.fixture_scorer import ScoreItems, Settings


# ----------------------------------------------------------------------
def _CreateItem(summary: str) -> Item:
    return Item(
        title="Title",
        summary=summary,
        url="https://example.com/item",
        published=datetime(2026, 12, 5, tzinfo=UTC),
        content="Content.",
        media_type="text/plain",
        reading_minutes=2,
    )


# ----------------------------------------------------------------------
def test_InstalledAndAvailable():
    registry = DiscoverPlugins()

    assert registry.manager.get_plugin("fixture_scorer") is fixture_scorer
    assert registry.CheckAvailability("fixture_scorer") is None
    assert Settings in registry.manager.hook.DeclareSettings()


# ----------------------------------------------------------------------
def test_ScoresBySummaryWithDefault():
    settings = Settings.FromMapping({"score": 0.25, "scores": {"Summary A": 1, "Summary C": 0}})

    items = [_CreateItem(f"Summary {name}") for name in ("A", "B", "C")]

    assert ScoreItems(items, settings) == [1, 0.25, 0]


# ----------------------------------------------------------------------
def test_DefaultSettings():
    assert ScoreItems([_CreateItem("Summary")], Settings()) == [0.5]


# ----------------------------------------------------------------------
@pytest.mark.parametrize(
    ("values", "exception", "message"),
    [
        ({"score": True}, TypeError, "Fixture score must be a number, not True."),
        ({"score": "1"}, TypeError, "Fixture score must be a number, not '1'."),
        ({"score": 1.5}, ValueError, "Fixture score must be from 0 to 1, not 1.5."),
        ({"score": math.nan}, ValueError, "Fixture score must be from 0 to 1, not nan."),
        ({"scores": []}, TypeError, "Fixture scores must be a mapping, not []."),
        (
            {"scores": {"Summary A": -0.1}},
            ValueError,
            "Fixture score for 'Summary A' must be from 0 to 1, not -0.1.",
        ),
    ],
)
def test_InvalidSettings(values: dict[str, object], exception: type[Exception], message: str):
    with pytest.raises(exception) as ex:
        Settings.FromMapping(values)

    assert str(ex.value) == message
