# noqa: CPY001

import textwrap

from pathlib import Path

import pytest

from DailyBriefing.configuration import Configuration
from DailyBriefing.settings import Settings


# ----------------------------------------------------------------------
_REQUIRED = {"profile": "profile.toml", "data_directory": "data", "scorer": "scorer"}


# ----------------------------------------------------------------------
def _Create(**values: object) -> Configuration:
    return Configuration.FromMapping({**_REQUIRED, **values})


# ----------------------------------------------------------------------
def test_Defaults():
    assert _Create() == _Create(
        finders=(),
        renderers=(),
        delivery_targets=(),
        settings=Settings(),
        plugins={},
    )


# ----------------------------------------------------------------------
def test_Load(tmp_path: Path):
    path = tmp_path / "configuration.toml"
    path.write_text(
        textwrap.dedent(
            """\
            profile = "profile.toml"
            data_directory = "data"
            scorer = "scorer"
            finders = ["finder"]
            renderers = ["renderer"]
            delivery_targets = ["target"]

            [settings]
            daily_limit_minutes = 90

            [plugins.finder]
            path = "candidates.toml"
            """
        ),
        encoding="utf-8",
    )

    assert Configuration.Load(path) == _Create(
        finders=("finder",),
        renderers=("renderer",),
        delivery_targets=("target",),
        settings=Settings(daily_limit_minutes=90),
        plugins={"finder": {"path": "candidates.toml"}},
    )


# ----------------------------------------------------------------------
@pytest.mark.parametrize(
    ("values", "error_type", "message"),
    [
        ({"profile": ""}, ValueError, "Profile path must not be empty."),
        ({"data_directory": 1}, TypeError, "Data directory must be a string, not 1."),
        (
            {"scorer": " scorer"},
            ValueError,
            "Scorer must not have leading or trailing whitespace, not ' scorer'.",
        ),
        ({"finders": "finder"}, TypeError, "Finders must be a list or tuple, not 'finder'."),
        ({"renderers": [""]}, ValueError, "Renderer must not be empty."),
        ({"delivery_targets": [None]}, TypeError, "Delivery target must be a string, not None."),
        ({"settings": {"unknown": 1}}, ValueError, "Unknown fields in settings: unknown."),
        ({"settings": 90}, TypeError, "Settings must be a mapping, not 90."),
        ({"plugins": []}, TypeError, "Plug-in sections must be a mapping, not []."),
    ],
)
def test_Invalid(values: dict[str, object], error_type: type[Exception], message: str):
    with pytest.raises(error_type) as ex:
        _Create(**values)

    assert str(ex.value) == message
