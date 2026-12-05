# noqa: CPY001

"""The operator's configuration file: files, plug-ins, and settings used by a build (architecture §5)."""

lazy from collections.abc import Mapping
from dataclasses import dataclass, field

from DailyBriefing.loadable import Loadable
from DailyBriefing.settings import Settings
from DailyBriefing.impl.validation import FreezeSequence, ValidateText


# ----------------------------------------------------------------------
@dataclass(frozen=True, kw_only=True)
class Configuration(Loadable):
    """Everything a build reads besides the profile; relative paths are relative to the working directory."""

    profile: str
    """TOML, YAML, or JSON profile file."""

    data_directory: str
    """Folder holding all local state."""  # (US-M1 AC3).

    scorer: str
    """Name of the scorer plug-in."""

    finders: tuple[str, ...] | list[str] = ()
    """Names of the finder plug-ins; stored as a tuple."""

    renderers: tuple[str, ...] | list[str] = ()
    """Names of the renderer plug-ins; stored as a tuple."""

    delivery_targets: tuple[str, ...] | list[str] = ()
    """Names of the delivery-target plug-ins; stored as a tuple."""

    settings: Settings = field(default_factory=Settings)
    """Values it omits keep their documented defaults."""  # (US-O4).

    plugins: Mapping[str, Mapping[str, object]] = field(default_factory=dict)
    """Configuration sections by plug-in name; a plug-in without one gets its settings' defaults."""  # (US-N1 AC2).

    # ----------------------------------------------------------------------
    def __post_init__(self) -> None:
        ValidateText("Profile path", self.profile)
        ValidateText("Data directory", self.data_directory)
        ValidateText("Scorer", self.scorer)

        for attribute, description in [
            ("finders", "Finder"),
            ("renderers", "Renderer"),
            ("delivery_targets", "Delivery target"),
        ]:
            for name in FreezeSequence(self, attribute, f"{description}s"):
                ValidateText(description, name)

        if not isinstance(self.settings, Settings):
            msg = f"Settings must be a mapping, not {self.settings!r}."
            raise TypeError(msg)

        if not isinstance(self.plugins, Mapping):
            msg = f"Plug-in sections must be a mapping, not {self.plugins!r}."
            raise TypeError(msg)
