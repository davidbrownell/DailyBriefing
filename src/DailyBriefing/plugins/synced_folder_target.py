# noqa: CPY001

"""Delivery target writing files into a folder that a sync client copies to devices (US-I1 AC2)."""

lazy from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from DailyBriefing.loadable import Loadable
from DailyBriefing.plugin import hookimpl
from DailyBriefing.impl.validation import ValidateText


# ----------------------------------------------------------------------
@dataclass(frozen=True, kw_only=True)
class Settings(Loadable):
    """The synced-folder target's configuration section."""

    path: str
    """Existing folder to write into; relative paths are relative to the working directory."""

    # ----------------------------------------------------------------------
    def __post_init__(self) -> None:
        ValidateText("Synced folder path", self.path)


# ----------------------------------------------------------------------
@hookimpl
def CheckAvailability() -> None:
    """Report availability; always available, because a missing folder is reported by `DeliverFiles`."""


# ----------------------------------------------------------------------
@hookimpl
def DeclareSettings() -> type[Loadable]:
    """Return the settings type."""

    return Settings


# ----------------------------------------------------------------------
@hookimpl
def DeliverFiles(files: Mapping[str, bytes], settings: Settings) -> None:
    """Write each file, replacing one of the same name."""

    root = Path(settings.path).resolve()

    # A missing folder usually means an unmounted drive or a typo; creating it would hide the digest from the sync client.
    if not root.is_dir():
        msg = f"'{root}' is not a folder." if root.exists() else f"'{root}' does not exist."
        raise FileNotFoundError(msg)

    for relative_path, content in files.items():
        destination = (root / relative_path).resolve()
        if not destination.is_relative_to(root) or destination == root:
            msg = f"'{relative_path}' is not a file path within '{root}'."
            raise ValueError(msg)

        destination.parent.mkdir(parents=True, exist_ok=True)

        # Writing beside the destination and renaming keeps sync clients from copying a partly written file.
        temporary_path = destination.with_name(f".{destination.name}.tmp")
        try:
            temporary_path.write_bytes(content)
            temporary_path.replace(destination)
        finally:
            temporary_path.unlink(missing_ok=True)
