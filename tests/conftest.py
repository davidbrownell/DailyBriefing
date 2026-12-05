# noqa: CPY001

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime

import pytest

from DailyBriefing import plugin_registry
from DailyBriefing.item import Item
from DailyBriefing.plugin import hookimpl


# ----------------------------------------------------------------------
@dataclass(frozen=True)
class _FakeEntryPoint:
    name: str
    target: object

    def load(self) -> object:
        if isinstance(self.target, Exception):
            raise self.target

        return self.target


# ----------------------------------------------------------------------
@pytest.fixture
def make_item() -> Callable[..., Item]:
    """Create a valid item, overriding only the fields a test cares about."""

    def Make(
        *,
        title: str = "Title",
        summary: str = "Summary.",
        url: str = "https://example.com/item",
        published: datetime = datetime(2026, 12, 5, tzinfo=UTC),
        content: str = "Content.",
        media_type: str = "text/plain",
        reading_minutes: int = 2,
        author: str | None = None,
    ) -> Item:
        return Item(
            title=title,
            summary=summary,
            url=url,
            published=published,
            content=content,
            media_type=media_type,
            reading_minutes=reading_minutes,
            author=author,
        )

    return Make


# ----------------------------------------------------------------------
@pytest.fixture
def make_plugin() -> Callable[[str | Exception | None], object]:
    """Create a plug-in whose availability check returns the given reason or raises the given exception."""

    def Make(availability: str | Exception | None) -> object:
        class TestPlugin:
            @hookimpl
            def CheckAvailability(self) -> str | None:
                if isinstance(availability, Exception):
                    raise availability

                return availability

        return TestPlugin()

    return Make


# ----------------------------------------------------------------------
@pytest.fixture
def install_plugins(monkeypatch: pytest.MonkeyPatch) -> Callable[..., None]:
    """Replace installed entry points with `(name, target)` pairs; an exception target is raised on load."""

    def Install(*entries: tuple[str, object]) -> None:
        def FakeEntryPoints(*, group: str) -> list[_FakeEntryPoint]:
            assert group == plugin_registry.ENTRY_POINT_GROUP
            return [_FakeEntryPoint(name, target) for name, target in entries]

        monkeypatch.setattr(plugin_registry, "entry_points", FakeEntryPoints)

    return Install
