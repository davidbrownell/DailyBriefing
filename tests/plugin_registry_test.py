# noqa: CPY001

import textwrap

from dataclasses import dataclass

import pytest

from DailyBriefing.loadable import Loadable
from DailyBriefing.plugin import hookimpl
from DailyBriefing.plugin_registry import DiscoverPlugins


# ----------------------------------------------------------------------
def test_NoPluginsInstalled(install_plugins):
    install_plugins()

    registry = DiscoverPlugins()

    assert registry.manager.list_name_plugin() == []
    assert registry.failures == {}


# ----------------------------------------------------------------------
def test_RegistersEachPlugin(install_plugins, make_plugin):
    first = make_plugin(None)
    second = make_plugin("Offline")
    install_plugins(("first", first), ("second", second))

    registry = DiscoverPlugins()

    assert registry.manager.list_name_plugin() == [("first", first), ("second", second)]
    assert registry.failures == {}


# ----------------------------------------------------------------------
def test_FailuresDoNotHideOtherPlugins(install_plugins, make_plugin):
    class Misspelled:
        @hookimpl
        def CheckAvailability(self) -> None:
            return None

        @hookimpl
        def DeclareSetings(self) -> None:
            return None

    class NoAvailabilityCheck:
        @hookimpl
        def DeclareCredentials(self) -> dict[str, str]:
            return {}

    class WrongArguments:
        @hookimpl
        def CheckAvailability(self, timeout: int) -> None:
            return None

    working = make_plugin(None)
    install_plugins(
        ("missing", ModuleNotFoundError("No module named 'missing'")),
        ("no_message", ImportError()),
        ("misspelled", Misspelled()),
        ("no_availability_check", NoAvailabilityCheck()),
        ("wrong_arguments", WrongArguments()),
        ("working", working),
    )

    registry = DiscoverPlugins()

    assert registry.manager.list_name_plugin() == [("working", working)]
    assert registry.failures == {
        "missing": "No module named 'missing'",
        "no_message": "ImportError",
        "misspelled": "Unknown hooks: DeclareSetings.",
        "no_availability_check": "CheckAvailability is not implemented.",
        "wrong_arguments": textwrap.dedent(
            """\
            Plugin 'wrong_arguments' for hook 'CheckAvailability'
            hookimpl definition: CheckAvailability(timeout: int) -> None
            Argument(s) {'timeout'} are declared in the hookimpl but can not be found in the hookspec"""
        ),
    }


# ----------------------------------------------------------------------
def test_DuplicateNamesAreRejected(install_plugins, make_plugin):
    install_plugins(("same", make_plugin(None)), ("same", make_plugin(None)), ("same", make_plugin(None)))

    registry = DiscoverPlugins()

    assert registry.manager.list_name_plugin() == []
    assert registry.failures == {"same": "Registered more than once."}


# ----------------------------------------------------------------------
@pytest.mark.parametrize(
    ("availability", "expected"),
    [
        (None, None),
        ("Offline", "Offline"),
        (RuntimeError("Timed out"), "Availability check failed: Timed out"),
        (RuntimeError(), "Availability check failed: RuntimeError"),
    ],
)
def test_CheckAvailability(install_plugins, make_plugin, availability, expected):
    install_plugins(("plugin", make_plugin(availability)))

    assert DiscoverPlugins().CheckAvailability("plugin") == expected


# ----------------------------------------------------------------------
def test_CheckAvailabilityOfUnloadedPlugin(install_plugins):
    install_plugins(("broken", ImportError("Missing dependency")))

    with pytest.raises(ValueError) as exc_info:
        DiscoverPlugins().CheckAvailability("broken")

    assert str(exc_info.value) == "'broken' is not a loaded plug-in."


# ----------------------------------------------------------------------
@dataclass(frozen=True, kw_only=True)
class _Settings(Loadable):
    path: str = "default"


# ----------------------------------------------------------------------
class _Finder:
    @hookimpl
    def CheckAvailability(self) -> None:
        return None

    @hookimpl
    def DeclareSettings(self) -> type[Loadable]:
        return _Settings

    @hookimpl
    def FindItems(self, topic: object, settings: object) -> list[object]:
        return [topic, settings]


# ----------------------------------------------------------------------
@pytest.mark.parametrize(
    ("section", "expected"),
    [
        ({}, _Settings()),
        ({"path": "configured"}, _Settings(path="configured")),
    ],
)
def test_LoadSettings(install_plugins, section, expected):
    install_plugins(("finder", _Finder()))

    assert DiscoverPlugins().LoadSettings("finder", section) == expected


# ----------------------------------------------------------------------
def test_LoadSettingsWhenNoneAreDeclared(install_plugins, make_plugin):
    install_plugins(("plugin", make_plugin(None)))

    assert DiscoverPlugins().LoadSettings("plugin", {"path": "ignored"}) is None


# ----------------------------------------------------------------------
def test_CallHookPassesOnlyTheArgumentsTheImplementationAccepts(install_plugins):
    install_plugins(("finder", _Finder()))

    result = DiscoverPlugins().CallHook(
        "finder", "FindItems", topic="topic", start=1, end=2, settings="settings"
    )

    assert result == ["topic", "settings"]


# ----------------------------------------------------------------------
def test_CallHookNotImplemented(install_plugins, make_plugin):
    install_plugins(("plugin", make_plugin(None)))

    with pytest.raises(ValueError) as exc_info:
        DiscoverPlugins().CallHook("plugin", "FindItems")

    assert str(exc_info.value) == "'plugin' does not implement FindItems."
