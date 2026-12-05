# noqa: CPY001

"""Hooks shared by every plug-in type (US-N1, decision record 0005)."""

lazy from collections.abc import Mapping
from typing import Protocol

import pluggy

from DailyBriefing import APP_NAME
lazy from DailyBriefing.loadable import Loadable


# ----------------------------------------------------------------------
hookspec = pluggy.HookspecMarker(APP_NAME)
hookimpl = pluggy.HookimplMarker(APP_NAME)


# ----------------------------------------------------------------------
class PluginSpec(Protocol):
    """Hooks a plug-in implements with `@hookimpl`; only `CheckAvailability` is required."""

    # ----------------------------------------------------------------------
    @hookspec
    def CheckAvailability(self) -> str | None:  # (US-N1 AC2).
        """Return `None` when usable now, otherwise the reason it is not; run before each use."""

    # ----------------------------------------------------------------------
    @hookspec
    def DeclareSettings(self) -> type[Loadable]:  # (US-N1 AC2).
        """Return the settings read from the plug-in's configuration section, with documented defaults."""

    # ----------------------------------------------------------------------
    @hookspec
    def DeclareCredentials(self) -> Mapping[str, str]:  # (US-N1 AC2).
        """Return the names of the credentials needed, each mapped to what the credential is used for."""
