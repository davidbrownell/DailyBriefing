# noqa: CPY001

"""Command-line entry point."""

from typing import Annotated

import typer

from DailyBriefing import APP_NAME, __version__


# ----------------------------------------------------------------------
app = typer.Typer(no_args_is_help=True)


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
# ----------------------------------------------------------------------
# ----------------------------------------------------------------------
if __name__ == "__main__":
    app()  # pragma: no cover
