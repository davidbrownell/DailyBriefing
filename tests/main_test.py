# noqa: CPY001

from typer.testing import CliRunner

from DailyBriefing import APP_NAME, __version__
from DailyBriefing.__main__ import app


# ----------------------------------------------------------------------
def test_Version():
    result = CliRunner().invoke(app, ["--version"])

    assert result.exit_code == 0
    assert result.output == f"{APP_NAME} v{__version__}\n"
