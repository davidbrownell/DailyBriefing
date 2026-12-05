# noqa: CPY001

"""Validation shared by domain models."""


# ----------------------------------------------------------------------
def ValidateMinutes(description: str, value: object) -> None:
    """Require an integer of at least 1."""

    # `type(...)` rather than `isinstance` so that booleans are rejected.
    if type(value) is not int:
        msg = f"{description} must be an integer, not {value!r}."
        raise TypeError(msg)

    if value < 1:
        msg = f"{description} must be at least 1 minute, not {value}."
        raise ValueError(msg)


# ----------------------------------------------------------------------
def ValidateText(description: str, value: object) -> None:
    """Require a non-empty string without leading or trailing whitespace."""

    if type(value) is not str:
        msg = f"{description} must be a string, not {value!r}."
        raise TypeError(msg)

    if not value.strip():
        msg = f"{description} must not be empty."
        raise ValueError(msg)

    # Padded names would otherwise bypass case-insensitive uniqueness checks.
    if value != value.strip():
        msg = f"{description} must not have leading or trailing whitespace, not {value!r}."
        raise ValueError(msg)
