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
lazy from DailyBriefing.loadable import Loadable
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

        # Every loaded plug-in implements the check (see `_ValidateHooks`).
        impl = cast(pluggy.HookImpl, self._GetHookImpl(name, "CheckAvailability"))

        try:
            return cast(str | None, impl.function())
        except Exception as ex:
            return f"Availability check failed: {DescribeError(ex)}"

    # ----------------------------------------------------------------------
    def LoadSettings(self, name: str, section: Mapping[str, object]) -> Loadable | None:
        """Create the loaded plug-in's settings from its configuration section; `None` when it declares none."""

        impl = self._GetHookImpl(name, "DeclareSettings")
        if impl is None:
            return None

        return cast(type[Loadable], impl.function()).FromMapping(section)

    # ----------------------------------------------------------------------
    def CallHook(self, name: str, hook: str, **kwargs: object) -> object:
        """Call one loaded plug-in's implementation of a hook, rather than every plug-in's."""

        impl = self._GetHookImpl(name, hook)
        if impl is None:
            msg = f"'{name}' does not implement {hook}."
            raise ValueError(msg)

        # Implementations may accept a subset of the hook's arguments, as when pluggy calls them.
        return impl.function(*(kwargs[argname] for argname in impl.argnames))

    # ----------------------------------------------------------------------
    # ----------------------------------------------------------------------
    # ----------------------------------------------------------------------
    def _GetHookImpl(self, name: str, hook: str) -> pluggy.HookImpl | None:
        if not self.manager.has_plugin(name):
            msg = f"'{name}' is not a loaded plug-in."
            raise ValueError(msg)

        return next(
            (impl for impl in getattr(self.manager.hook, hook).get_hookimpls() if impl.plugin_name == name),
            None,
        )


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
            failures[entry_point.name] = DescribeError(ex)

    return PluginRegistry(manager=manager, failures=failures)


# ----------------------------------------------------------------------
def DescribeError(ex: Exception) -> str:
    """Return the exception's message, or its type when it has none, such as a bare `assert`."""

    return str(ex) or type(ex).__name__


# ----------------------------------------------------------------------
# ----------------------------------------------------------------------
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
