# noqa: CPY001

"""Renderer producing one self-contained HTML file (US-H1, US-H2, decision record 0006)."""

from html import escape
from urllib.parse import urlsplit

lazy from DailyBriefing.digest import Digest
lazy from DailyBriefing.item import Item
lazy from DailyBriefing.loadable import Loadable
from DailyBriefing.plugin import hookimpl


# ----------------------------------------------------------------------
@hookimpl
def CheckAvailability() -> None:
    """Report availability; always available, because it uses nothing outside the process."""


# ----------------------------------------------------------------------
@hookimpl
def RenderDigest(digest: Digest, settings: Loadable | None) -> dict[str, bytes]:  # noqa: ARG001 # pluggy matches hook arguments by name.
    """Return the digest as `<date>.html`, with no external resources so that it reads offline."""  # (US-H2 AC1).

    title = f"Daily Briefing {digest.date.isoformat()}"
    contents: list[str] = []
    sections: list[str] = []

    for section_index, section in enumerate(digest.sections, 1):
        section_title = f"{escape(section.title)} ({_FormatMinutes(section.reading_minutes)})"  # (US-H1 AC1).
        entries: list[str] = []
        articles: list[str] = []

        for item_index, item in enumerate(section.items, 1):
            item_id = f"item-{section_index}-{item_index}"
            entries.append(
                f'<li><a href="#{item_id}">{escape(item.title)}</a> ({_FormatMinutes(item.reading_minutes)})</li>'
            )
            articles.append(_RenderItem(item_id, item))

        contents.append(
            f'<li><a href="#section-{section_index}">{section_title}</a><ul>{"".join(entries)}</ul></li>'
        )
        sections.append(
            f'<section id="section-{section_index}"><h2>{section_title}</h2>{"".join(articles)}</section>'
        )

    body = (
        f"<nav><h2>Contents</h2><ul>{''.join(contents)}</ul></nav>{''.join(sections)}"
        if sections
        else "<p>Nothing was selected today.</p>"
    )

    document = (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{title}</title></head>"
        f"<body><h1>{title} ({_FormatMinutes(digest.reading_minutes)})</h1>{body}</body></html>\n"
    )

    return {f"{digest.date.isoformat()}.html": document.encode("utf-8")}


# ----------------------------------------------------------------------
# ----------------------------------------------------------------------
# ----------------------------------------------------------------------
def _FormatMinutes(minutes: int) -> str:
    return f"{minutes} min"


# ----------------------------------------------------------------------
def _RenderItem(item_id: str, item: Item) -> str:
    metadata = [
        escape(urlsplit(item.url).hostname or ""),
        *([escape(item.author)] if item.author is not None else []),
        item.published.date().isoformat(),
        _FormatMinutes(item.reading_minutes),
        f'<a href="{escape(item.url)}">Original</a>',
    ]  # (US-H1 AC2).

    # Other formats need extraction (roadmap PR 34) before they can be shown without network access.
    if item.media_type == "text/plain" and isinstance(item.content, str):
        content = "".join(
            f"<p>{escape(paragraph.strip())}</p>"
            for paragraph in item.content.split("\n\n")
            if paragraph.strip()
        )
    else:
        content = f"<p>{escape(item.summary)}</p>"

    return (
        f'<article id="{item_id}"><h3>{escape(item.title)}</h3>'
        f"<p>{' · '.join(metadata)}</p>{content}</article>"
    )
