# noqa: CPY001

import sqlite3
import subprocess
import sys
import textwrap

from contextlib import closing
from pathlib import Path

import pytest

from DailyBriefing.state_store import StateStore


# ----------------------------------------------------------------------
@pytest.fixture
def store_path(tmp_path: Path) -> Path:
    path = tmp_path / "data" / "state.sqlite3"

    with StateStore(path, 1) as store, store.Transaction() as connection:
        connection.execute("CREATE TABLE counter (value INTEGER)")
        connection.execute("INSERT INTO counter VALUES (0)")

    return path


# ----------------------------------------------------------------------
def _ReadCounter(path: Path) -> int:
    with StateStore(path, 1) as store, store.Transaction() as connection:
        return connection.execute("SELECT value FROM counter").fetchone()[0]


# ----------------------------------------------------------------------
def test_CommittedWritesPersist(store_path: Path):
    with StateStore(store_path, 1) as store, store.Transaction() as connection:
        connection.execute("UPDATE counter SET value = 7")

    assert _ReadCounter(store_path) == 7


# ----------------------------------------------------------------------
def test_InterruptedTransactionRollsBack(store_path: Path):
    with StateStore(store_path, 1) as store:
        with pytest.raises(KeyboardInterrupt), store.Transaction() as connection:
            connection.execute("UPDATE counter SET value = 7")
            raise KeyboardInterrupt

        with store.Transaction() as connection:
            assert connection.execute("SELECT value FROM counter").fetchone()[0] == 0


# ----------------------------------------------------------------------
def test_FailedCommitRollsBack(store_path: Path):
    with StateStore(store_path, 0.1) as store:
        with closing(sqlite3.connect(store_path, autocommit=True)) as reader:
            reader.execute("BEGIN")
            reader.execute("SELECT value FROM counter").fetchall()

            with pytest.raises(sqlite3.OperationalError) as ex, store.Transaction() as connection:
                connection.execute("UPDATE counter SET value = 7")

            reader.execute("COMMIT")

        assert str(ex.value) == "database is locked"
        assert _ReadCounter(store_path) == 0

        with store.Transaction() as connection:
            assert connection.execute("SELECT value FROM counter").fetchone()[0] == 0


# ----------------------------------------------------------------------
def test_WriterTimesOutWhileAnotherHoldsTheLock(store_path: Path):
    with StateStore(store_path, 1) as holder, holder.Transaction():
        with StateStore(store_path, 0.1) as waiter:
            with pytest.raises(sqlite3.OperationalError) as ex, waiter.Transaction():
                pass

    assert str(ex.value) == "database is locked"


# ----------------------------------------------------------------------
def test_ConcurrentProcessesLoseNoUpdates(store_path: Path):
    processes = 4
    increments = 25

    script = textwrap.dedent(
        f"""\
        from pathlib import Path

        from DailyBriefing.state_store import StateStore

        with StateStore(Path({str(store_path)!r}), 60) as store:
            for _ in range({increments}):
                with store.Transaction() as connection:
                    (value,) = connection.execute("SELECT value FROM counter").fetchone()
                    connection.execute("UPDATE counter SET value = ?", (value + 1,))
        """,
    )

    children = [subprocess.Popen([sys.executable, "-c", script]) for _ in range(processes)]

    assert [child.wait() for child in children] == [0] * processes
    assert _ReadCounter(store_path) == processes * increments
