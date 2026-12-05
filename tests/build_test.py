# noqa: CPY001

import textwrap

from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

import pytest

from DailyBriefing.build import Build, BuildResult
from DailyBriefing.configuration import Configuration
from DailyBriefing.digest import Digest, Section
from DailyBriefing.item import Item
from DailyBriefing.plugin import hookimpl
from DailyBriefing.plugin_registry import DiscoverPlugins
from DailyBriefing.plugins import fixture_finder, fixture_scorer, html_renderer, synced_folder_target


# ----------------------------------------------------------------------
_NOW = datetime(2026, 12, 5, 12, tzinfo=UTC)


# ----------------------------------------------------------------------
class _WrongScoreCount:
    @hookimpl
    def CheckAvailability(self) -> None:
        return None

    @hookimpl
    def ScoreItems(self) -> list[float]:
        return []


# ----------------------------------------------------------------------
@pytest.fixture
def build(tmp_path: Path, install_plugins, make_plugin) -> Callable[..., BuildResult]:
    """Build from a profile and candidates on disk, overriding only the configuration a test cares about."""

    (tmp_path / "profile.yaml").write_text(
        textwrap.dedent(
            """\
            daily_limit_minutes: 10
            categories:
              - name: Sports
                allotment_minutes: 5
                topics:
                  - {name: Seahawks, weight: 1}
                  - {name: Mariners, weight: 1}
              - name: News
                allotment_minutes: 5
                topics:
                  - {name: Weather, weight: 1}
            """
        ),
        encoding="utf-8",
    )

    (tmp_path / "candidates.yaml").write_text(
        textwrap.dedent(
            """\
            topics:
              - name: Seahawks
                items:
                  - {title: Win, summary: Win., url: "https://example.com/item", published: 2026-12-05T08:00:00Z, content: Content., media_type: text/plain, reading_minutes: 3}
                  - {title: Old, summary: Old., url: "https://example.com/item", published: 2026-12-04T11:59:59Z, content: Content., media_type: text/plain, reading_minutes: 1}
              - name: Mariners
                items:
                  - {title: Trade, summary: Trade., url: "https://example.com/item", published: 2026-12-04T12:00:00Z, content: Content., media_type: text/plain, reading_minutes: 2}
                  - {title: Win, summary: Win., url: "https://example.com/item", published: 2026-12-05T08:00:00Z, content: Content., media_type: text/plain, reading_minutes: 3}
              - name: Weather
                items:
                  - {title: Rain, summary: Rain., url: "https://example.com/item", published: 2026-12-05T08:00:00Z, content: Content., media_type: text/plain, reading_minutes: 4}
                  - {title: Storm, summary: Storm., url: "https://example.com/item", published: 2026-12-05T08:00:00Z, content: Content., media_type: text/plain, reading_minutes: 5}
            """
        ),
        encoding="utf-8",
    )

    (tmp_path / "out").mkdir()

    install_plugins(
        ("fixture_finder", fixture_finder),
        ("fixture_scorer", fixture_scorer),
        ("html_renderer", html_renderer),
        ("synced_folder_target", synced_folder_target),
        ("offline", make_plugin("Offline")),
        ("wrong_score_count", _WrongScoreCount()),
    )

    def Build_(*, dry_run: bool = False, **overrides: object) -> BuildResult:
        values: dict[str, object] = {
            "profile": str(tmp_path / "profile.yaml"),
            "data_directory": str(tmp_path / "data"),
            "scorer": "fixture_scorer",
            "finders": ["fixture_finder"],
            "renderers": ["html_renderer"],
            "delivery_targets": ["synced_folder_target"],
            "plugins": {
                "fixture_finder": {"path": str(tmp_path / "candidates.yaml")},
                "fixture_scorer": {"scores": {"Win.": 0.9, "Storm.": 0.8, "Rain.": 0.5, "Trade.": 0.2}},
                "synced_folder_target": {"path": str(tmp_path / "out")},
            },
            **overrides,
        }

        return Build(Configuration.FromMapping(values), DiscoverPlugins(), _NOW, dry_run=dry_run)

    return Build_


# ----------------------------------------------------------------------
@pytest.fixture
def expected_digest(make_item: Callable[..., Item]) -> Digest:
    """Highest scores within the profile's 10 minutes, grouped by the first topic that found each item."""

    def Make(
        title: str, reading_minutes: int, published: datetime = datetime(2026, 12, 5, 8, tzinfo=UTC)
    ) -> Item:
        return make_item(
            title=title, summary=f"{title}.", published=published, reading_minutes=reading_minutes
        )

    return Digest(
        date=_NOW.date(),
        sections=[
            Section(title="Seahawks", items=[Make("Win", 3)]),
            Section(title="Mariners", items=[Make("Trade", 2, datetime(2026, 12, 4, 12, tzinfo=UTC))]),
            Section(title="Weather", items=[Make("Storm", 5)]),
        ],
    )


# ----------------------------------------------------------------------
def test_BuildsAndDelivers(build, expected_digest: Digest, tmp_path: Path):
    result = build()

    assert result == BuildResult(digest=expected_digest, profile_rejection=None, failures=[])
    assert [path.name for path in (tmp_path / "out").iterdir()] == ["2026-12-05.html"]
    assert (tmp_path / "out" / "2026-12-05.html").read_bytes() == html_renderer.RenderDigest(
        expected_digest, None
    )["2026-12-05.html"]


# ----------------------------------------------------------------------
def test_DryRunDeliversNothing(build, expected_digest: Digest, tmp_path: Path):
    result = build(dry_run=True)

    assert result.digest == expected_digest
    assert list((tmp_path / "out").iterdir()) == []


# ----------------------------------------------------------------------
def test_FailingPluginsAreSkipped(build, expected_digest: Digest, tmp_path: Path):
    result = build(
        finders=["offline", "fixture_finder"],
        renderers=["missing", "html_renderer"],
        delivery_targets=["offline", "synced_folder_target"],
    )

    assert result == BuildResult(
        digest=expected_digest,
        profile_rejection=None,
        failures=[
            "Finder 'offline': Unavailable: Offline",
            "Renderer 'missing': 'missing' is not a loaded plug-in.",
            "Delivery target 'offline': Unavailable: Offline",
        ],
    )
    assert (tmp_path / "out" / "2026-12-05.html").is_file()


# ----------------------------------------------------------------------
def test_ScorerIsNotCalledWithoutCandidates(build):
    result = build(finders=[], scorer="offline")

    assert result == BuildResult(
        digest=Digest(date=_NOW.date(), sections=[]), profile_rejection=None, failures=[]
    )


# ----------------------------------------------------------------------
@pytest.mark.parametrize(
    ("scorer", "error_type", "message"),
    [
        ("offline", RuntimeError, "Unavailable: Offline"),
        ("wrong_score_count", ValueError, "Scorer 'wrong_score_count' returned 0 scores for 4 items."),
    ],
)
def test_ScorerFailureStopsTheBuild(
    build, tmp_path: Path, scorer: str, error_type: type[Exception], message: str
):
    with pytest.raises(error_type) as ex:
        build(scorer=scorer)

    assert str(ex.value) == message
    assert list((tmp_path / "out").iterdir()) == []


# ----------------------------------------------------------------------
def test_RejectedProfileFallsBackToLastValidProfile(build, expected_digest: Digest, tmp_path: Path):
    build()

    profile_path = tmp_path / "profile.yaml"
    profile_path.write_text("categories: []\n", encoding="utf-8")

    result = build()

    assert result == BuildResult(
        digest=expected_digest,
        profile_rejection=f"'{profile_path}': A profile must contain at least one category.",
        failures=[],
    )
