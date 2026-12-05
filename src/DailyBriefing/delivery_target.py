# noqa: CPY001

"""Hooks implemented by delivery-target plug-ins (architecture §3.2)."""

lazy from collections.abc import Mapping
from typing import Protocol

lazy from DailyBriefing.loadable import Loadable
from DailyBriefing.plugin import hookspec


# ----------------------------------------------------------------------
class DeliveryTargetSpec(Protocol):
    """Hooks a delivery-target plug-in implements with `@hookimpl`, in addition to those in `PluginSpec`."""

    # ----------------------------------------------------------------------
    @hookspec
    def DeliverFiles(self, files: Mapping[str, bytes], settings: Loadable | None) -> None:  # (US-I1).
        """Move the files of one output format, by relative path as a renderer returned them, to the target.

        Raise when the files could not be delivered.
        `settings` is the plug-in's own, read from its configuration section; `None` when it declares none.
        """
