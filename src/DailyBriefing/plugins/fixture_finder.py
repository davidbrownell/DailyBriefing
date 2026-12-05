# noqa: CPY001

"""Finder that reads candidates from a local file, so that builds and tests need no network access (US-N4)."""

from dataclasses import dataclass
lazy from datetime import datetime
from pathlib import Path

from DailyBriefing.item import Item
from DailyBriefing.loadable import Loadable
from DailyBriefing.plugin import hookimpl
from DailyBriefing.impl.validation import FreezeSequence, ValidateText
lazy from DailyBriefing.profile import Topic


# ----------------------------------------------------------------------
@dataclass(frozen=True, kw_only=True)
class Settings(Loadable):
    """The fixture finder's configuration section."""

    path: str
    """TOML, YAML, or JSON file containing a `Fixture`; relative paths are relative to the working directory."""

    # ----------------------------------------------------------------------
    def __post_init__(self) -> None:
        ValidateText("Fixture path", self.path)


# ----------------------------------------------------------------------
@dataclass(frozen=True, kw_only=True)
class FixtureTopic(Loadable, nested=("items", Item)):
    """Candidates for every profile topic with this name, ignoring case."""

    name: str
    items: tuple[Item, ...] | list[Item]
    """Stored as a tuple."""

    # ----------------------------------------------------------------------
    def __post_init__(self) -> None:
        ValidateText("Fixture topic name", self.name)
        FreezeSequence(self, "items", f"Fixture topic '{self.name}': items")


# ----------------------------------------------------------------------
@dataclass(frozen=True, kw_only=True)
class Fixture(Loadable, nested=("topics", FixtureTopic)):
    """Contents of the fixture file."""

    topics: tuple[FixtureTopic, ...] | list[FixtureTopic]
    """Stored as a tuple."""

    # ----------------------------------------------------------------------
    def __post_init__(self) -> None:
        FreezeSequence(self, "topics", "Fixture topics")


# ----------------------------------------------------------------------
@hookimpl
def CheckAvailability() -> None:
    """Report availability; always available, because a missing or invalid file is reported by `FindItems`."""


# ----------------------------------------------------------------------
@hookimpl
def DeclareSettings() -> type[Loadable]:
    """Return the settings type."""

    return Settings


# ----------------------------------------------------------------------
@hookimpl
def FindItems(topic: Topic, start: datetime, end: datetime, settings: Settings) -> list[Item]:
    """Read the file on every call, so that edits take effect at the next build."""

    name = topic.name.casefold()

    return [
        item
        for fixture_topic in Fixture.Load(Path(settings.path)).topics
        if fixture_topic.name.casefold() == name
        for item in fixture_topic.items
        if start <= item.published < end
    ]
