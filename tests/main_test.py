# noqa: CPY001

import textwrap

from typer.testing import CliRunner

from DailyBriefing import APP_NAME, __version__
from DailyBriefing.__main__ import app


# ----------------------------------------------------------------------
def test_Version():
    result = CliRunner().invoke(app, ["--version"])

    assert result.exit_code == 0
    assert result.output == f"{APP_NAME} v{__version__}\n"


# ----------------------------------------------------------------------
def test_PluginsListWithNoPlugins(install_plugins):
    install_plugins()

    result = CliRunner().invoke(app, ["plugins", "list"])

    assert result.exit_code == 0
    assert result.output == "No plug-ins are installed.\n"


# ----------------------------------------------------------------------
def test_PluginsList(install_plugins, make_plugin):
    install_plugins(
        ("unavailable", make_plugin("Offline")),
        ("broken", ImportError("Missing dependency")),
        ("available_plugin", make_plugin(None)),
    )

    result = CliRunner().invoke(app, ["plugins", "list"])

    assert result.exit_code == 0
    assert result.output == textwrap.dedent(
        """\
        available_plugin  Available
        broken            Failed to load: Missing dependency
        unavailable       Unavailable: Offline
        """
    )
