# noqa: CPY001

"""Hooks implemented by finder plug-ins (architecture §3.2)."""

lazy from collections.abc import Sequence
lazy from datetime import datetime
from typing import Protocol

lazy from DailyBriefing.item import Item
lazy from DailyBriefing.loadable import Loadable
from DailyBriefing.plugin import hookspec
lazy from DailyBriefing.profile import Topic


# ----------------------------------------------------------------------
class FinderSpec(Protocol):
    """Hooks a finder plug-in implements with `@hookimpl`, in addition to those in `PluginSpec`."""

    # ----------------------------------------------------------------------
    @hookspec
    def FindItems(
        self,
        topic: Topic,
        start: datetime,
        end: datetime,
        settings: Loadable | None,
    ) -> Sequence[Item]:
        """Return candidates for the topic published from `start` up to, but not including, `end`.

        `settings` is the plug-in's own, read from its configuration section; `None` when it declares none.
        """
