# noqa: CPY001

"""Reads the reader-edited profile file, falling back to the last valid profile (US-B2)."""

import json
lazy import sqlite3

from dataclasses import asdict, dataclass
lazy from pathlib import Path

from DailyBriefing.profile import Profile
lazy from DailyBriefing.state_store import StateStore


# ----------------------------------------------------------------------
@dataclass(frozen=True, kw_only=True)
class LoadedProfile:
    """The profile to use for a run."""

    profile: Profile

    rejection: str | None = None
    """Why the file was rejected in favor of the last valid profile; `None` when the file was used."""  # (US-B2 AC2).


# ----------------------------------------------------------------------
def LoadProfile(path: Path, state_store: StateStore) -> LoadedProfile:
    """Read the profile file on every call, so that edits take effect at the next build."""  # (US-B2 AC1).

    try:
        profile = Profile.Load(path)
    except (FileNotFoundError, TypeError, ValueError) as ex:
        with state_store.Transaction() as connection:
            _EnsureTable(connection)
            row = connection.execute("SELECT content FROM last_valid_profile").fetchone()

        if row is None:
            raise

        return LoadedProfile(profile=Profile.FromMapping(json.loads(row[0])), rejection=str(ex))

    with state_store.Transaction() as connection:
        _EnsureTable(connection)
        connection.execute(
            "INSERT OR REPLACE INTO last_valid_profile (id, content) VALUES (1, ?)",
            (json.dumps(asdict(profile)),),
        )

    return LoadedProfile(profile=profile)


# ----------------------------------------------------------------------
# ----------------------------------------------------------------------
# ----------------------------------------------------------------------
def _EnsureTable(connection: sqlite3.Connection) -> None:
    # The profile's fields are stored rather than the file's text, so that the fallback is independent of the file's format.
    connection.execute(
        "CREATE TABLE IF NOT EXISTS last_valid_profile (id INTEGER PRIMARY KEY CHECK (id = 1), content TEXT NOT NULL)"
    )
