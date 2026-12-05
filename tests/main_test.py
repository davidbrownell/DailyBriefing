# noqa: CPY001

import re
import textwrap

from datetime import UTC, datetime
from pathlib import Path

import pytest

from typer.testing import CliRunner

from DailyBriefing import APP_NAME, __version__
from DailyBriefing.__main__ import app


# ----------------------------------------------------------------------
class _FixedDatetime(datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 12, 5, 12, tzinfo=UTC)

    def astimezone(self, tz=None):
        return self


# ----------------------------------------------------------------------
@pytest.fixture
def configuration_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Configuration for one candidate, built with the installed plug-ins at a fixed time."""

    monkeypatch.setattr("DailyBriefing.__main__.datetime", _FixedDatetime)

    (tmp_path / "profile.yaml").write_text(
        "categories: [{name: News, allotment_minutes: 5, topics: [{name: Weather, weight: 1}]}]\n",
        encoding="utf-8",
    )
    (tmp_path / "candidates.yaml").write_text(
        textwrap.dedent(
            """\
            topics:
              - name: Weather
                items:
                  - {title: Rain, summary: Rain., url: "https://example.com/item", published: 2026-12-05T08:00:00Z, content: Content., media_type: text/plain, reading_minutes: 4}
            """
        ),
        encoding="utf-8",
    )
    (tmp_path / "out").mkdir()

    path = tmp_path / "configuration.yaml"
    path.write_text(
        textwrap.dedent(
            f"""\
            profile: {tmp_path / "profile.yaml"}
            data_directory: {tmp_path / "data"}
            scorer: fixture_scorer
            finders: [fixture_finder]
            renderers: [html_renderer]
            delivery_targets: [synced_folder_target]
            plugins:
              fixture_finder: {{path: {tmp_path / "candidates.yaml"}}}
              synced_folder_target: {{path: {tmp_path / "out"}}}
            """
        ),
        encoding="utf-8",
    )

    return path


# ----------------------------------------------------------------------
def _Invoke(*args: str) -> tuple[int, str]:
    """Run a command, returning its exit code and output with elapsed times replaced, since they vary."""

    result = CliRunner().invoke(app, list(args))

    return result.exit_code, re.sub(r"\d+:\d{2}:\d{2}\.\d+", "<time>", result.output)


# ----------------------------------------------------------------------
_DIGEST_OUTPUT = textwrap.dedent(
    """\
    Daily Briefing 2026-12-05 (4 min)
      Weather (4 min)
        Rain (4 min)
    """
)


# ----------------------------------------------------------------------
def test_Build(configuration_path: Path):
    assert _Invoke("build", str(configuration_path)) == (
        0,
        f"Building...DONE! (0, <time>)\n\n{_DIGEST_OUTPUT}\nResults: DONE! (0, <time>)\n\n",
    )
    assert (configuration_path.parent / "out" / "2026-12-05.html").is_file()


# ----------------------------------------------------------------------
def test_BuildDryRunWithRejectedProfile(configuration_path: Path):
    _Invoke("build", str(configuration_path))

    out_path = configuration_path.parent / "out" / "2026-12-05.html"
    out_path.unlink()

    profile_path = configuration_path.parent / "profile.yaml"
    profile_path.write_text("categories: []\n", encoding="utf-8")

    configuration_path.write_text(
        configuration_path.read_text(encoding="utf-8").replace(
            "[fixture_finder]", "[fixture_finder, missing]"
        ),
        encoding="utf-8",
    )

    assert _Invoke("build", str(configuration_path), "--dry-run") == (
        1,
        textwrap.dedent(
            f"""\
            Building...
              WARNING: Using the last valid profile. '{profile_path}': A profile must contain at least one category.
              WARNING: Finder 'missing': 'missing' is not a loaded plug-in.
            DONE! (1, <time>)

            """
        )
        + _DIGEST_OUTPUT
        + "INFO: Dry run: nothing was delivered.\n\nResults: DONE! (1, <time>)\n\n",
    )
    assert not out_path.exists()


# ----------------------------------------------------------------------
def test_BuildError(tmp_path: Path):
    path = tmp_path / "configuration.yaml"

    assert _Invoke("build", str(path)) == (
        -1,
        textwrap.dedent(
            f"""\
            Building...
              ERROR: '{path}' does not exist.
            DONE! (-1, <time>)


            Results: DONE! (-1, <time>)

            """
        ),
    )


# ----------------------------------------------------------------------
def test_Version():
    result = CliRunner().invoke(app, ["--version"])

    assert result.exit_code == 0
    assert result.output == f"{APP_NAME} v{__version__}\n"


# ----------------------------------------------------------------------
def test_PluginsListWithNoPlugins(install_plugins):
    install_plugins()

    assert _Invoke("plugins", "list") == (
        0,
        "INFO: No plug-ins are installed.\n\nResults: DONE! (0, <time>)\n\n",
    )


# ----------------------------------------------------------------------
def test_PluginsList(install_plugins, make_plugin):
    install_plugins(
        ("unavailable", make_plugin("Offline")),
        ("broken", ImportError("Missing dependency")),
        ("available_plugin", make_plugin(None)),
    )

    assert _Invoke("plugins", "list") == (
        0,
        textwrap.dedent(
            """\
            available_plugin  Available
            broken            Failed to load: Missing dependency
            unavailable       Unavailable: Offline

            Results: DONE! (0, <time>)

            """
        ),
    )
