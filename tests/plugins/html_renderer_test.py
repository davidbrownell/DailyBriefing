# noqa: CPY001

from collections.abc import Callable
from datetime import UTC, date, datetime

from DailyBriefing.digest import Digest, Section
from DailyBriefing.item import Item
from DailyBriefing.plugin_registry import DiscoverPlugins
from DailyBriefing.plugins import html_renderer
from DailyBriefing.plugins.html_renderer import RenderDigest


# ----------------------------------------------------------------------
_DATE = date(2026, 12, 5)

_HEAD = (
    '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
    '<meta name="viewport" content="width=device-width, initial-scale=1">'
    "<title>Daily Briefing 2026-12-05</title></head>"
)


# ----------------------------------------------------------------------
def _Render(digest: Digest) -> str:
    files = RenderDigest(digest, None)

    assert list(files) == ["2026-12-05.html"]
    return files["2026-12-05.html"].decode("utf-8")


# ----------------------------------------------------------------------
def test_InstalledAndAvailable():
    registry = DiscoverPlugins()

    assert registry.manager.get_plugin("html_renderer") is html_renderer
    assert registry.CheckAvailability("html_renderer") is None


# ----------------------------------------------------------------------
def test_RendersSectionsWithContentsAndMetadata(make_item: Callable[..., Item]):
    plain = make_item(
        title="Storms <ahead>",
        url="https://www.example.com/storms?a=1&b=2",
        published=datetime(2026, 12, 4, 23, tzinfo=UTC),
        content="First & foremost.\n\n  \n\nSecond paragraph.\n",
        reading_minutes=3,
        author="Ann O'Neil",
    )
    other = make_item(
        title="Snow",
        summary="Snow <summary>.",
        url="https://news.example.org/snow",
        content="<p>Snow.</p>",
        media_type="text/html",
        reading_minutes=2,
    )
    traffic = make_item(title="Roads", url="https://roads.example.net/", reading_minutes=4)

    digest = Digest(
        date=_DATE,
        sections=[
            Section(title="Weather & Climate", items=[plain, other]),
            Section(title="Traffic", items=[traffic]),
        ],
    )

    assert _Render(digest) == (
        f"{_HEAD}<body><h1>Daily Briefing 2026-12-05 (9 min)</h1>"
        "<nav><h2>Contents</h2><ul>"
        '<li><a href="#section-1">Weather &amp; Climate (5 min)</a><ul>'
        '<li><a href="#item-1-1">Storms &lt;ahead&gt;</a> (3 min)</li>'
        '<li><a href="#item-1-2">Snow</a> (2 min)</li>'
        "</ul></li>"
        '<li><a href="#section-2">Traffic (4 min)</a><ul>'
        '<li><a href="#item-2-1">Roads</a> (4 min)</li>'
        "</ul></li>"
        "</ul></nav>"
        '<section id="section-1"><h2>Weather &amp; Climate (5 min)</h2>'
        '<article id="item-1-1"><h3>Storms &lt;ahead&gt;</h3>'
        "<p>www.example.com · Ann O&#x27;Neil · 2026-12-04 · 3 min · "
        '<a href="https://www.example.com/storms?a=1&amp;b=2">Original</a></p>'
        "<p>First &amp; foremost.</p><p>Second paragraph.</p></article>"
        '<article id="item-1-2"><h3>Snow</h3>'
        '<p>news.example.org · 2026-12-05 · 2 min · <a href="https://news.example.org/snow">Original</a></p>'
        "<p>Snow &lt;summary&gt;.</p></article>"
        "</section>"
        '<section id="section-2"><h2>Traffic (4 min)</h2>'
        '<article id="item-2-1"><h3>Roads</h3>'
        '<p>roads.example.net · 2026-12-05 · 4 min · <a href="https://roads.example.net/">Original</a></p>'
        "<p>Content.</p></article>"
        "</section>"
        "</body></html>\n"
    )


# ----------------------------------------------------------------------
def test_EmptyDigest():
    assert _Render(Digest(date=_DATE, sections=[])) == (
        f"{_HEAD}<body><h1>Daily Briefing 2026-12-05 (0 min)</h1><p>Nothing was selected today.</p></body></html>\n"
    )
