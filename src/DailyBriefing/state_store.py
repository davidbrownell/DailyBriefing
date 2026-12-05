# noqa: CPY001

"""Local state whose writes are transactional and serialized across processes (US-M1 AC3, US-N6)."""

import sqlite3

lazy from collections.abc import Generator
from contextlib import contextmanager
lazy from pathlib import Path
from typing import Self


# ----------------------------------------------------------------------
class StateStore:
    """A SQLite database file on the local disk."""

    # ----------------------------------------------------------------------
    def __init__(self, path: Path, lock_timeout_seconds: float) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)

        # Transactions are begun explicitly, so that each one takes the write lock up front.
        self._connection = sqlite3.connect(path, timeout=lock_timeout_seconds, autocommit=True)

    # ----------------------------------------------------------------------
    def __enter__(self) -> Self:
        return self

    # ----------------------------------------------------------------------
    def __exit__(self, *args: object) -> None:
        self._connection.close()

    # ----------------------------------------------------------------------
    @contextmanager
    def Transaction(self) -> Generator[sqlite3.Connection]:
        """Run statements atomically; other processes wait until the transaction ends."""

        # `IMMEDIATE` so that concurrent writers wait for the lock instead of failing part-way.
        self._connection.execute("BEGIN IMMEDIATE")

        try:
            yield self._connection

            # `COMMIT` can fail while a reader holds its lock; the rollback below releases the write lock.
            self._connection.execute("COMMIT")
        except BaseException:
            # SQLite rolls back on some errors itself; a second `ROLLBACK` would mask the original error.
            if self._connection.in_transaction:
                self._connection.execute("ROLLBACK")

            raise
