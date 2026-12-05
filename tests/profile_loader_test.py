# noqa: CPY001

import textwrap

from collections.abc import Iterator
from pathlib import Path

import pytest

from DailyBriefing.profile import Category, Profile, Topic
from DailyBriefing.profile_loader import LoadedProfile, LoadProfile
from DailyBriefing.state_store import StateStore


_VALID_CONTENT = """\
    daily_limit_minutes: 45
    categories:
      - name: Local Sports
        allotment_minutes: 15
        topics:
          - name: Seahawks
            weight: 2
            search_terms: [Seattle Seahawks, NFL]
          - name: Mariners
            weight: 0.5
      - name: News
        allotment_minutes: 30
    """


# ----------------------------------------------------------------------
@pytest.fixture
def profile_file(tmp_path: Path) -> Path:
    return tmp_path / "profile.yaml"


# ----------------------------------------------------------------------
@pytest.fixture
def state_store(tmp_path: Path) -> Iterator[StateStore]:
    with StateStore(tmp_path / "state.sqlite3", 1) as store:
        yield store


# ----------------------------------------------------------------------
def _Load(path: Path, store: StateStore, content: str) -> LoadedProfile:
    path.write_text(textwrap.dedent(content), encoding="utf-8")
    return LoadProfile(path, store)


# ----------------------------------------------------------------------
def test_ValidFile(profile_file: Path, state_store: StateStore):
    assert _Load(profile_file, state_store, _VALID_CONTENT) == LoadedProfile(
        profile=Profile(
            daily_limit_minutes=45,
            categories=(
                Category(
                    name="Local Sports",
                    allotment_minutes=15,
                    topics=(
                        Topic(name="Seahawks", weight=2, search_terms=("Seattle Seahawks", "NFL")),
                        Topic(name="Mariners", weight=0.5),
                    ),
                ),
                Category(name="News", allotment_minutes=30),
            ),
        ),
    )


# ----------------------------------------------------------------------
def test_InvalidFileFallsBackToLastValidProfile(profile_file: Path, state_store: StateStore):
    _Load(profile_file, state_store, _VALID_CONTENT)
    edited = _Load(
        profile_file,
        state_store,
        """\
        categories:
          - name: Weather
            allotment_minutes: 5
        """,
    )

    assert _Load(profile_file, state_store, "categories: []\n") == LoadedProfile(
        profile=edited.profile,
        rejection=f"'{profile_file}': A profile must contain at least one category.",
    )


# ----------------------------------------------------------------------
def test_MissingFileFallsBackToLastValidProfile(profile_file: Path, state_store: StateStore):
    valid = _Load(profile_file, state_store, _VALID_CONTENT)
    profile_file.unlink()

    assert LoadProfile(profile_file, state_store) == LoadedProfile(
        profile=valid.profile,
        rejection=f"'{profile_file}' does not exist.",
    )


# ----------------------------------------------------------------------
def test_InvalidFileWithoutValidProfileRaises(profile_file: Path, state_store: StateStore):
    with pytest.raises(ValueError) as ex:
        _Load(profile_file, state_store, "categories: []\n")

    assert str(ex.value) == f"'{profile_file}': A profile must contain at least one category."
