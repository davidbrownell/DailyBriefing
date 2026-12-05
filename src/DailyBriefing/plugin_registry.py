# noqa: CPY001

"""Finds installed plug-ins at run time (decision record 0005)."""

lazy from collections.abc import Mapping
from dataclasses import dataclass
from importlib.metadata import entry_points
from typing import cast

import pluggy

from DailyBriefing import APP_NAME
from DailyBriefing.delivery_target import DeliveryTargetSpec
from DailyBriefing.finder import FinderSpec
from DailyBriefing.plugin import PluginSpec
from DailyBriefing.renderer import RendererSpec
from DailyBriefing.scorer import ScorerSpec


# ----------------------------------------------------------------------
ENTRY_POINT_GROUP = "DailyBriefing.plugins"


# ----------------------------------------------------------------------
@dataclass(frozen=True, kw_only=True)
class PluginRegistry:
    """Installed plug-ins."""

    manager: pluggy.PluginManager
    """Plug-ins that loaded, by name; hooks are called through `manager.hook`."""

    failures: Mapping[str, str]
    """Reasons that plug-ins could not be loaded, by name, so that one broken plug-in does not hide the others."""

    # ----------------------------------------------------------------------
    def CheckAvailability(self, name: str) -> str | None:
        """Return `None` when the loaded plug-in is usable now, otherwise the reason it is not, including a check that raised."""

        impl = next(
            (
                impl
                for impl in self.manager.hook.CheckAvailability.get_hookimpls()
                if impl.plugin_name == name
            ),
            None,
        )
        if impl is None:
            msg = f"'{name}' is not a loaded plug-in."
            raise ValueError(msg)

        try:
            return cast(str | None, impl.function())
        except Exception as ex:
            return f"Availability check failed: {_DescribeError(ex)}"


# ----------------------------------------------------------------------
def DiscoverPlugins() -> PluginRegistry:
    """Load and register every installed plug-in."""  # (US-N1 AC1).

    manager = pluggy.PluginManager(APP_NAME)
    manager.add_hookspecs(PluginSpec)
    manager.add_hookspecs(FinderSpec)
    manager.add_hookspecs(ScorerSpec)
    manager.add_hookspecs(RendererSpec)
    manager.add_hookspecs(DeliveryTargetSpec)

    failures: dict[str, str] = {}

    # `PluginManager.load_setuptools_entrypoints` stops at the first plug-in that fails to load.
    for entry_point in entry_points(group=ENTRY_POINT_GROUP):
        # Plug-ins are chosen by name, so an ambiguous name must not resolve to either plug-in.
        if manager.has_plugin(entry_point.name) or entry_point.name in failures:
            manager.unregister(name=entry_point.name)
            failures[entry_point.name] = "Registered more than once."
            continue

        try:
            plugin = entry_point.load()
            manager.register(plugin, name=entry_point.name)
            _ValidateHooks(manager.get_hookcallers(plugin) or [])
        except Exception as ex:
            manager.unregister(name=entry_point.name)
            failures[entry_point.name] = _DescribeError(ex)

    return PluginRegistry(manager=manager, failures=failures)


# ----------------------------------------------------------------------
# ----------------------------------------------------------------------
# ----------------------------------------------------------------------
def _DescribeError(ex: Exception) -> str:
    # Some exceptions, such as a bare `assert`, have no message; the type is then the only reason available.
    return str(ex) or type(ex).__name__


# ----------------------------------------------------------------------
def _ValidateHooks(callers: list[pluggy.HookCaller]) -> None:
    # pluggy accepts implementations of hooks it has no specification for, such as misspelled hooks.
    unknown = sorted(caller.name for caller in callers if caller.spec is None)
    if unknown:
        msg = f"Unknown hooks: {', '.join(unknown)}."
        raise TypeError(msg)

    if not any(caller.name == "CheckAvailability" for caller in callers):
        msg = "CheckAvailability is not implemented."
        raise TypeError(msg)
