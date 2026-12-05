# noqa: CPY001

from collections.abc import Callable
from dataclasses import dataclass

import pytest

from DailyBriefing import plugin_registry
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
