# noqa: CPY001

"""Hooks implemented by renderer plug-ins (architecture §3.2)."""

lazy from collections.abc import Mapping
from typing import Protocol

lazy from DailyBriefing.digest import Digest
lazy from DailyBriefing.loadable import Loadable
from DailyBriefing.plugin import hookspec


# ----------------------------------------------------------------------
class RendererSpec(Protocol):
    """Hooks a renderer plug-in implements with `@hookimpl`, in addition to those in `PluginSpec`."""

    # ----------------------------------------------------------------------
    @hookspec
    def RenderDigest(self, digest: Digest, settings: Loadable | None) -> Mapping[str, bytes]:
        """Return the files of one output format, by relative path, so that a format may span several files.

        The output must be readable with no network access (US-H2 AC1).
        `settings` is the plug-in's own, read from its configuration section; `None` when it declares none.
        """
