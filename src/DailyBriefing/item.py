# noqa: CPY001

"""A piece of content that may be included in a digest."""

from dataclasses import dataclass
from datetime import datetime
from urllib.parse import urlsplit

from DailyBriefing.loadable import Loadable
from DailyBriefing.impl.validation import ValidateMinutes, ValidateText


# ----------------------------------------------------------------------
@dataclass(frozen=True, kw_only=True)
class Item(Loadable):
    """Content and the metadata shown with it."""

    title: str
    """Headline shown in the contents and above the content."""  # (US-H1 AC2).

    summary: str
    """Short description of the content."""

    url: str
    """Absolute http or https link to the original."""  # (US-H1 AC2).

    published: datetime
    """Timezone-aware, so that items from different sources compare correctly."""

    content: str | bytes
    """The original's content in its own format; `bytes` for binary formats such as PDF."""

    media_type: str
    """Format of `content`, such as `text/html`, `text/markdown`, or `application/pdf`."""

    reading_minutes: int
    """Estimated by the item's producer at the configured reading speed, since the core cannot read every format."""  # (US-H1 AC1, US-F2 AC3).

    author: str | None = None
    """`None` when unknown."""  # (US-H1 AC2).

    # ----------------------------------------------------------------------
    def __post_init__(self) -> None:
        ValidateText("Item title", self.title)

        context = f"Item '{self.title}'"

        ValidateText(f"{context}: summary", self.summary)

        if type(self.url) is not str:
            msg = f"{context}: url must be a string, not {self.url!r}."
            raise TypeError(msg)

        parts = urlsplit(self.url)

        # `urlsplit` discards whitespace and control characters, so its parts alone would validate a
        # different URL than the one stored.
        if (
            " " in self.url
            or not self.url.isprintable()
            or parts.scheme not in ("http", "https")
            or not parts.hostname
        ):
            msg = f"{context}: url must be an absolute http or https URL, not {self.url!r}."
            raise ValueError(msg)

        if not isinstance(self.published, datetime):
            msg = f"{context}: published must be a datetime, not {self.published!r}."
            raise TypeError(msg)

        if self.published.utcoffset() is None:
            msg = f"{context}: published must include a timezone."
            raise ValueError(msg)

        if type(self.content) not in (str, bytes):
            msg = f"{context}: content must be a string or bytes, not {self.content!r}."
            raise TypeError(msg)

        if not self.content or self.content.isspace():
            msg = f"{context}: content must not be empty."
            raise ValueError(msg)

        ValidateText(f"{context}: media type", self.media_type)

        ValidateMinutes(f"{context}: reading minutes", self.reading_minutes)

        if self.author is not None:
            ValidateText(f"{context}: author", self.author)
