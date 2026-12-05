# noqa: CPY001

"""Dataclasses created from TOML, YAML, or JSON files chosen by extension (decision records 0002 and 0004)."""

import json
import tomllib

lazy from collections.abc import Callable
from dataclasses import MISSING, dataclass, fields
lazy from pathlib import Path
from typing import Self

import yaml


# ----------------------------------------------------------------------
# A dataclass so that subclasses satisfy the type checker's requirements for `fields`.
@dataclass(frozen=True)
class Loadable:
    """Base for frozen dataclasses that can be read from a file."""

    # ----------------------------------------------------------------------
    def __init_subclass__(cls, *, nested: tuple[str, type[Loadable]] | None = None, **kwargs: object) -> None:
        """`nested` names the field that holds a list of items, and the type of those items.

        Fields typed as a single `Loadable` are built from mappings without being named here.
        """

        super().__init_subclass__(**kwargs)

        if nested is not None:
            _NESTED[cls] = nested

    # ----------------------------------------------------------------------
    @classmethod
    def FromMapping(cls, values: object) -> Self:
        """Create an instance from parsed content, such as a mapping read from a file."""

        return _Build(cls, values, "")

    # ----------------------------------------------------------------------
    @classmethod
    def Load(cls, path: Path) -> Self:
        """Read an instance from a TOML, YAML, or JSON file; fields it omits keep their defaults."""

        parser = _PARSERS.get(path.suffix.lower())
        if parser is None:
            msg = f"'{path}' must have one of these extensions: {', '.join(_PARSERS)}."
            raise ValueError(msg)

        if not path.is_file():
            msg = f"'{path}' is not a file." if path.exists() else f"'{path}' does not exist."
            raise FileNotFoundError(msg)

        try:
            values = parser(path.read_text(encoding="utf-8"))
        except (UnicodeDecodeError, tomllib.TOMLDecodeError, json.JSONDecodeError, yaml.YAMLError) as ex:
            msg = f"'{path}' could not be parsed: {ex}"
            raise ValueError(msg) from ex

        try:
            # An empty YAML file parses as `None`.
            return cls.FromMapping({} if values is None else values)
        except (TypeError, ValueError) as ex:
            msg = f"'{path}': {ex}"
            raise type(ex)(msg) from ex


# ----------------------------------------------------------------------
# ----------------------------------------------------------------------
# ----------------------------------------------------------------------
_NESTED: dict[type[Loadable], tuple[str, type[Loadable]]] = {}

_PARSERS: dict[str, Callable[[str], object]] = {
    ".toml": tomllib.loads,
    ".yaml": yaml.safe_load,
    ".yml": yaml.safe_load,
    ".json": json.loads,
}


# ----------------------------------------------------------------------
def _Build[T: Loadable](cls: type[T], values: object, location: str) -> T:
    description = location or f"the {cls.__name__.lower()}"

    if not isinstance(values, dict):
        msg = f"Expected a mapping for {description}, not {values!r}."
        raise TypeError(msg)

    unknown = values.keys() - {field.name for field in fields(cls)}
    if unknown:
        msg = f"Unknown fields in {description}: {', '.join(sorted(map(str, unknown)))}."
        raise ValueError(msg)

    missing = [
        field.name
        for field in fields(cls)
        if field.default is MISSING and field.default_factory is MISSING and field.name not in values
    ]
    if missing:
        msg = f"Missing required fields in {description}: {', '.join(missing)}."
        raise ValueError(msg)

    arguments = dict(values)
    prefix = f"{location}." if location else ""

    # Other types are left for the class's own validation to reject.
    for field in fields(cls):
        value = arguments.get(field.name)
        if isinstance(field.type, type) and issubclass(field.type, Loadable) and isinstance(value, dict):
            arguments[field.name] = _Build(field.type, value, f"{prefix}{field.name}")

    nested = _NESTED.get(cls)
    if nested is not None:
        name, item_cls = nested
        items = arguments.get(name)

        if isinstance(items, list):
            arguments[name] = [
                _Build(item_cls, item, f"{prefix}{name}[{index}]") for index, item in enumerate(items)
            ]

    return cls(**arguments)
