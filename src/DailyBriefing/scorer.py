# noqa: CPY001

"""Hooks implemented by scorer plug-ins (architecture §3.2)."""

lazy from collections.abc import Sequence
from typing import Protocol

lazy from DailyBriefing.item import Item
lazy from DailyBriefing.loadable import Loadable
from DailyBriefing.plugin import hookspec


# ----------------------------------------------------------------------
class ScorerSpec(Protocol):
    """Hooks a scorer plug-in implements with `@hookimpl`, in addition to those in `PluginSpec`."""

    # ----------------------------------------------------------------------
    @hookspec
    def ScoreItems(self, items: Sequence[Item], settings: Loadable | None) -> Sequence[float]:
        """Return a score from 0 (irrelevant) to 1 (most relevant) for each item, in the same order.

        `settings` is the plug-in's own, read from its configuration section; `None` when it declares none.
        """
