# noqa: CPY001

"""The reader's interests as categories and topics (US-B1)."""

import math

from collections import Counter
lazy from collections.abc import Sequence
from dataclasses import dataclass

from DailyBriefing.impl.loadable import Loadable


# ----------------------------------------------------------------------
@dataclass(frozen=True, kw_only=True)
class Topic(Loadable):
    """A specific interest within a category."""

    name: str
    """Unique within its category, ignoring case."""

    weight: float
    """Relative importance; positive and finite."""  # (US-B1 AC1).

    search_terms: tuple[str, ...] | list[str] = ()
    """Optional terms that help finders locate content; stored as a tuple."""  # (US-B1 AC1).

    # ----------------------------------------------------------------------
    def __post_init__(self) -> None:
        _ValidateText("Topic name", self.name)

        context = f"Topic '{self.name}'"

        # `type(...)` rather than `isinstance` so that booleans are rejected.
        if type(self.weight) not in (int, float):
            msg = f"{context}: weight must be a number, not {self.weight!r}."
            raise TypeError(msg)

        if not 0 < self.weight < math.inf:
            msg = f"{context}: weight must be positive and finite, not {self.weight}."
            raise ValueError(msg)

        for term in _FreezeSequence(self, "search_terms", f"{context}: search terms"):
            _ValidateText(f"{context}: search term", term)


# ----------------------------------------------------------------------
@dataclass(frozen=True, kw_only=True)
class Category(Loadable, nested=("topics", Topic)):
    """A grouping of topics with a reading-minute allotment."""

    name: str
    """Unique within the profile, ignoring case."""

    allotment_minutes: int
    """Reading minutes reserved for this category's items."""

    topics: tuple[Topic, ...] | list[Topic] = ()
    """Empty when the category's default topics apply; stored as a tuple."""

    # ----------------------------------------------------------------------
    def __post_init__(self) -> None:
        _ValidateText("Category name", self.name)

        context = f"Category '{self.name}'"

        _ValidateMinutes(f"{context}: allotment", self.allotment_minutes)
        topics = _FreezeSequence(self, "topics", f"{context}: topics")
        _ValidateUnique(f"{context}: topic", [topic.name for topic in topics])


# ----------------------------------------------------------------------
@dataclass(frozen=True, kw_only=True)
class Profile(Loadable, nested=("categories", Category)):
    """The reader's categories and daily reading limit."""

    categories: tuple[Category, ...] | list[Category]
    """At least one; stored as a tuple."""

    daily_limit_minutes: int | None = None
    """`None` when the configured default applies."""  # (US-F2 AC1).

    # ----------------------------------------------------------------------
    def __post_init__(self) -> None:
        categories = _FreezeSequence(self, "categories", "Categories")

        if not categories:
            msg = "A profile must contain at least one category."
            raise ValueError(msg)

        _ValidateUnique("Category", [category.name for category in categories])

        if self.daily_limit_minutes is not None:
            _ValidateMinutes("Daily limit", self.daily_limit_minutes)


# ----------------------------------------------------------------------
# ----------------------------------------------------------------------
# ----------------------------------------------------------------------
def _FreezeSequence[T](instance: object, attribute: str, description: str) -> tuple[T, ...]:
    value = getattr(instance, attribute)

    # A bare string would otherwise be accepted as a sequence of one-character items.
    if type(value) not in (list, tuple):
        msg = f"{description} must be a list or tuple, not {value!r}."
        raise TypeError(msg)

    value = tuple(value)

    # Lists are converted so that frozen instances stay immutable and hashable.
    object.__setattr__(instance, attribute, value)
    return value


# ----------------------------------------------------------------------
def _ValidateText(description: str, value: object) -> None:
    if type(value) is not str:
        msg = f"{description} must be a string, not {value!r}."
        raise TypeError(msg)

    if not value.strip():
        msg = f"{description} must not be empty."
        raise ValueError(msg)

    # Padded names would otherwise bypass the case-insensitive uniqueness checks.
    if value != value.strip():
        msg = f"{description} must not have leading or trailing whitespace, not {value!r}."
        raise ValueError(msg)


# ----------------------------------------------------------------------
def _ValidateMinutes(description: str, value: object) -> None:
    if type(value) is not int:
        msg = f"{description} must be an integer, not {value!r}."
        raise TypeError(msg)

    if value < 1:
        msg = f"{description} must be at least 1 minute, not {value}."
        raise ValueError(msg)


# ----------------------------------------------------------------------
def _ValidateUnique(description: str, names: Sequence[str]) -> None:
    counts = Counter(name.casefold() for name in names)
    duplicates = sorted({name for name in names if counts[name.casefold()] > 1})

    if duplicates:
        msg = f"{description} names must be unique, ignoring case: {', '.join(duplicates)}."
        raise ValueError(msg)
