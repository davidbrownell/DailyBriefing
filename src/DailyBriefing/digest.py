# noqa: CPY001

"""Selected items grouped for rendering (US-H1)."""

from dataclasses import dataclass
from datetime import date

lazy from DailyBriefing.item import Item
from DailyBriefing.impl.validation import FreezeSequence, ValidateText


# ----------------------------------------------------------------------
@dataclass(frozen=True, kw_only=True)
class Section:
    """Items about one topic."""

    title: str
    """Shown in the contents and above the items."""

    items: tuple[Item, ...] | list[Item]
    """At least one, in reading order; stored as a tuple."""

    # ----------------------------------------------------------------------
    @property
    def reading_minutes(self) -> int:
        """Total reading time of the section's items."""  # (US-H1 AC1).

        return sum(item.reading_minutes for item in self.items)

    # ----------------------------------------------------------------------
    def __post_init__(self) -> None:
        ValidateText("Section title", self.title)

        if not FreezeSequence(self, "items", f"Section '{self.title}': items"):
            msg = f"Section '{self.title}' must contain at least one item."
            raise ValueError(msg)


# ----------------------------------------------------------------------
@dataclass(frozen=True, kw_only=True)
class Digest:
    """Everything one build delivers."""

    date: date
    """Day the digest is built for."""

    sections: tuple[Section, ...] | list[Section]
    """In reading order; empty when nothing was selected. Stored as a tuple."""

    # ----------------------------------------------------------------------
    @property
    def reading_minutes(self) -> int:
        """Total reading time of every section."""

        return sum(section.reading_minutes for section in self.sections)

    # ----------------------------------------------------------------------
    def __post_init__(self) -> None:
        # `datetime` is a subclass of `date`, but a time of day would be meaningless here.
        if type(self.date) is not date:
            msg = f"Digest date must be a date, not {self.date!r}."
            raise TypeError(msg)

        FreezeSequence(self, "sections", "Digest sections")
