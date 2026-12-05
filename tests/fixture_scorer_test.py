# noqa: CPY001

import math

from collections.abc import Callable

import pytest

from DailyBriefing.item import Item
from DailyBriefing.plugin_registry import DiscoverPlugins
from DailyBriefing.plugins import fixture_scorer
from DailyBriefing.plugins.fixture_scorer import ScoreItems, Settings


# ----------------------------------------------------------------------
def test_InstalledAndAvailable():
    registry = DiscoverPlugins()

    assert registry.manager.get_plugin("fixture_scorer") is fixture_scorer
    assert registry.CheckAvailability("fixture_scorer") is None
    assert Settings in registry.manager.hook.DeclareSettings()


# ----------------------------------------------------------------------
def test_ScoresBySummaryWithDefault(make_item: Callable[..., Item]):
    settings = Settings.FromMapping({"score": 0.25, "scores": {"Summary A": 1, "Summary C": 0}})

    items = [make_item(summary=f"Summary {name}") for name in ("A", "B", "C")]

    assert ScoreItems(items, settings) == [1, 0.25, 0]


# ----------------------------------------------------------------------
def test_DefaultSettings(make_item: Callable[..., Item]):
    assert ScoreItems([make_item()], Settings()) == [0.5]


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
