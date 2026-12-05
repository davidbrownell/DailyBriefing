# noqa: CPY001

"""Command-line entry point."""

import sys

lazy from collections.abc import Generator
from contextlib import contextmanager
from datetime import datetime
lazy from pathlib import Path
from typing import Annotated

import typer

from dbrownell_Common.Streams.DoneManager import DoneManager, Flags as DoneManagerFlags

from DailyBriefing import APP_NAME, __version__
from DailyBriefing.build import Build
from DailyBriefing.configuration import Configuration
from DailyBriefing.plugin_registry import DiscoverPlugins


# ----------------------------------------------------------------------
app = typer.Typer(no_args_is_help=True)

plugins_app = typer.Typer(no_args_is_help=True, help="Inspect installed plug-ins.")
app.add_typer(plugins_app, name="plugins")

_VerboseOption = Annotated[bool, typer.Option("--verbose", help="Write verbose information to the terminal.")]
_DebugOption = Annotated[bool, typer.Option("--debug", help="Write debug information to the terminal.")]


# ----------------------------------------------------------------------
def _OnVersion(*, value: bool) -> None:
    if value:
        typer.echo(f"{APP_NAME} v{__version__}")
        raise typer.Exit


# ----------------------------------------------------------------------
@app.callback()
def Main(
    *,
    version: Annotated[  # Consumed by its eager callback.
        bool,
        typer.Option("--version", callback=_OnVersion, is_eager=True, help="Show the version and exit."),
    ] = False,
) -> None:
    """Generate a daily briefing based on personal interests for offline consumption."""


# ----------------------------------------------------------------------
@app.command("build")
def BuildDigest(
    configuration_path: Annotated[
        Path, typer.Argument(metavar="CONFIGURATION", help="TOML, YAML, or JSON configuration file.")
    ],
    *,
    dry_run: Annotated[
        bool, typer.Option("--dry-run", help="Render the digest without delivering it.")
    ] = False,  # (US-L4).
    verbose: _VerboseOption = False,
    debug: _DebugOption = False,
) -> None:
    """Build today's digest and deliver it to every configured target."""

    with _CreateDoneManager(verbose=verbose, debug=debug) as dm:
        # Exceptions are displayed and suppressed here, so that the result, not a traceback, ends the process.
        with dm.Nested("Building", suffix="\n", suppress_exceptions=True) as build_dm:
            result = Build(
                Configuration.Load(configuration_path),
                DiscoverPlugins(),
                datetime.now().astimezone(),
                dry_run=dry_run,
            )

            if result.profile_rejection is not None:
                build_dm.WriteWarning(f"Using the last valid profile. {result.profile_rejection}")

            for failure in result.failures:
                build_dm.WriteWarning(failure)

        if build_dm.result < 0:
            return

        digest = result.digest

        dm.WriteLine(f"Daily Briefing {digest.date.isoformat()} ({digest.reading_minutes} min)")
        for section in digest.sections:
            dm.WriteLine(f"  {section.title} ({section.reading_minutes} min)")
            for item in section.items:
                dm.WriteLine(f"    {item.title} ({item.reading_minutes} min)")

        if dry_run:
            dm.WriteInfo("Dry run: nothing was delivered.")


# ----------------------------------------------------------------------
@plugins_app.command("list")
def ListPlugins(
    *,
    verbose: _VerboseOption = False,
    debug: _DebugOption = False,
) -> None:
    """List installed plug-ins and whether each is available."""  # (US-N2).

    with _CreateDoneManager(verbose=verbose, debug=debug) as dm:
        registry = DiscoverPlugins()

        statuses = {name: f"Failed to load: {reason}" for name, reason in registry.failures.items()}

        for name, _ in registry.manager.list_name_plugin():
            reason = registry.CheckAvailability(name)
            statuses[name] = "Available" if reason is None else f"Unavailable: {reason}"

        if not statuses:
            dm.WriteInfo("No plug-ins are installed.")
            return

        width = max(map(len, statuses))
        for name in sorted(statuses):
            dm.WriteLine(f"{name:<{width}}  {statuses[name]}")


# ----------------------------------------------------------------------
# ----------------------------------------------------------------------
# ----------------------------------------------------------------------
@contextmanager
def _CreateDoneManager(*, verbose: bool, debug: bool) -> Generator[DoneManager]:
    # `sys.stdout` is passed explicitly, since the default argument is bound when the module is imported.
    with DoneManager.CreateCommandLine(
        sys.stdout, flags=DoneManagerFlags.Create(verbose=verbose, debug=debug)
    ) as dm:
        yield dm


# ----------------------------------------------------------------------
# ----------------------------------------------------------------------
# ----------------------------------------------------------------------
if __name__ == "__main__":
    app()  # pragma: no cover
