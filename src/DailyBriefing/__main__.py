# noqa: CPY001

"""Command-line entry point."""

from typing import Annotated

import typer

from DailyBriefing import APP_NAME, __version__
from DailyBriefing.plugin_registry import DiscoverPlugins


# ----------------------------------------------------------------------
app = typer.Typer(no_args_is_help=True)

plugins_app = typer.Typer(no_args_is_help=True, help="Inspect installed plug-ins.")
app.add_typer(plugins_app, name="plugins")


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
@plugins_app.command("list")
def ListPlugins() -> None:
    """List installed plug-ins and whether each is available."""  # (US-N2).

    registry = DiscoverPlugins()

    statuses = {name: f"Failed to load: {reason}" for name, reason in registry.failures.items()}

    for name, _ in registry.manager.list_name_plugin():
        reason = registry.CheckAvailability(name)
        statuses[name] = "Available" if reason is None else f"Unavailable: {reason}"

    if not statuses:
        typer.echo("No plug-ins are installed.")
        return

    width = max(map(len, statuses))
    for name in sorted(statuses):
        typer.echo(f"{name:<{width}}  {statuses[name]}")


# ----------------------------------------------------------------------
# ----------------------------------------------------------------------
# ----------------------------------------------------------------------
if __name__ == "__main__":
    app()  # pragma: no cover
