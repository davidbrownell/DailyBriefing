# noqa: CPY001

import textwrap

from dataclasses import dataclass, field
from pathlib import Path

import pytest

from DailyBriefing.loadable import Loadable


# ----------------------------------------------------------------------
@dataclass(frozen=True, kw_only=True)
class Leaf(Loadable):
    name: str = "leaf"
    count: int = 1

    def __post_init__(self) -> None:
        if self.count < 1:
            msg = f"count must be at least 1, not {self.count}."
            raise ValueError(msg)


# ----------------------------------------------------------------------
@dataclass(frozen=True, kw_only=True)
class Branch(Loadable, nested=("leaves", Leaf)):
    title: str
    leaves: list[Leaf] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not isinstance(self.leaves, list):
            msg = f"leaves must be a list, not {self.leaves!r}."
            raise TypeError(msg)


# ----------------------------------------------------------------------
@dataclass(frozen=True, kw_only=True)
class Tree(Loadable, nested=("branches", Branch)):
    branches: list[Branch]
    root: Leaf = field(default_factory=Leaf)


# ----------------------------------------------------------------------
def _Write(path: Path, content: str) -> Path:
    path.write_text(textwrap.dedent(content), encoding="utf-8")
    return path


# ----------------------------------------------------------------------
@pytest.mark.parametrize(
    ("filename", "content"),
    [
        (
            "tree.toml",
            """\
            [[branches]]
            title = "a"

            [[branches.leaves]]
            name = "x"
            count = 2

            [[branches.leaves]]

            [[branches]]
            title = "b"
            """,
        ),
        (
            "tree.yaml",
            """\
            branches:
              - title: a
                leaves:
                  - name: x
                    count: 2
                  - {}
              - title: b
            """,
        ),
        (
            "tree.YML",
            """\
            branches:
              - title: a
                leaves:
                  - name: x
                    count: 2
                  - {}
              - title: b
            """,
        ),
        (
            "tree.json",
            '{"branches": [{"title": "a", "leaves": [{"name": "x", "count": 2}, {}]}, {"title": "b"}]}',
        ),
    ],
    ids=["toml", "yaml", "yml", "json"],
)
def test_LoadNestedContentWithDefaults(tmp_path: Path, filename: str, content: str):
    assert Tree.Load(_Write(tmp_path / filename, content)) == Tree(
        branches=[
            Branch(title="a", leaves=[Leaf(name="x", count=2), Leaf()]),
            Branch(title="b"),
        ],
    )


# ----------------------------------------------------------------------
def test_FromMappingNestedMapping():
    assert Tree.FromMapping({"branches": [], "root": {"count": 2}}) == Tree(branches=[], root=Leaf(count=2))


# ----------------------------------------------------------------------
def test_LoadEmptyYamlUsesDefaults(tmp_path: Path):
    assert Leaf.Load(_Write(tmp_path / "leaf.yaml", "")) == Leaf()


# ----------------------------------------------------------------------
def test_LoadMissingFile(tmp_path: Path):
    path = tmp_path / "leaf.toml"

    with pytest.raises(FileNotFoundError) as ex:
        Leaf.Load(path)

    assert str(ex.value) == f"'{path}' does not exist."


# ----------------------------------------------------------------------
def test_LoadPathIsNotAFile(tmp_path: Path):
    path = tmp_path / "leaf.toml"
    path.mkdir()

    with pytest.raises(FileNotFoundError) as ex:
        Leaf.Load(path)

    assert str(ex.value) == f"'{path}' is not a file."


# ----------------------------------------------------------------------
def test_LoadUnsupportedExtension(tmp_path: Path):
    path = tmp_path / "leaf.ini"

    with pytest.raises(ValueError) as ex:
        Leaf.Load(path)

    assert str(ex.value) == f"'{path}' must have one of these extensions: .toml, .yaml, .yml, .json."


# ----------------------------------------------------------------------
@pytest.mark.parametrize(
    ("filename", "content", "error"),
    [
        ("leaf.toml", "count = \n", "Invalid value (at line 1, column 9)"),
        (
            "leaf.yaml",
            "a: b: c",
            textwrap.dedent(
                """\
                mapping values are not allowed here
                  in "<unicode string>", line 1, column 5:
                    a: b: c
                        ^""",
            ),
        ),
        ("leaf.json", '{"a": }', "Expecting value: line 1 column 7 (char 6)"),
    ],
    ids=["toml", "yaml", "json"],
)
def test_LoadInvalidContent(tmp_path: Path, filename: str, content: str, error: str):
    path = _Write(tmp_path / filename, content)

    with pytest.raises(ValueError) as ex:
        Leaf.Load(path)

    assert str(ex.value) == f"'{path}' could not be parsed: {error}"


# ----------------------------------------------------------------------
def test_LoadInvalidEncoding(tmp_path: Path):
    path = tmp_path / "leaf.toml"
    path.write_bytes(b"\xff")

    with pytest.raises(ValueError) as ex:
        Leaf.Load(path)

    assert (
        str(ex.value)
        == f"'{path}' could not be parsed: 'utf-8' codec can't decode byte 0xff in position 0: invalid start byte"
    )


# ----------------------------------------------------------------------
@pytest.mark.parametrize(
    ("content", "error_type", "error"),
    [
        ("[1]", TypeError, "Expected a mapping for the leaf, not [1]."),
        ('{"count": 0}', ValueError, "count must be at least 1, not 0."),
    ],
    ids=["structure", "validation"],
)
def test_LoadErrorsNameThePath(tmp_path: Path, content: str, error_type: type[Exception], error: str):
    path = _Write(tmp_path / "leaf.json", content)

    with pytest.raises(error_type) as ex:
        Leaf.Load(path)

    assert str(ex.value) == f"'{path}': {error}"


# ----------------------------------------------------------------------
@pytest.mark.parametrize(
    ("cls", "values", "error_type", "message"),
    [
        (Leaf, "leaf", TypeError, "Expected a mapping for the leaf, not 'leaf'."),
        (Leaf, {"speed": 1, 2: 3}, ValueError, "Unknown fields in the leaf: 2, speed."),
        (Branch, {}, ValueError, "Missing required fields in the branch: title."),
        (
            Tree,
            {"branches": [{"title": "a", "leaves": [{}, "x"]}]},
            TypeError,
            "Expected a mapping for branches[0].leaves[1], not 'x'.",
        ),
        (
            Tree,
            {"branches": [{"title": "a", "leaves": [{"color": "red"}]}]},
            ValueError,
            "Unknown fields in branches[0].leaves[0]: color.",
        ),
        (Tree, {"branches": [{}]}, ValueError, "Missing required fields in branches[0]: title."),
        (Branch, {"title": "a", "leaves": "x"}, TypeError, "leaves must be a list, not 'x'."),
        (Tree, {"branches": [], "root": {"color": "red"}}, ValueError, "Unknown fields in root: color."),
    ],
    ids=[
        "not-mapping",
        "unknown-fields",
        "missing-field",
        "nested-not-mapping",
        "nested-unknown-field",
        "nested-missing-field",
        "nested-not-list",
        "nested-mapping-unknown-field",
    ],
)
def test_FromMappingInvalid(cls: type[Loadable], values: object, error_type: type[Exception], message: str):
    with pytest.raises(error_type) as ex:
        cls.FromMapping(values)

    assert str(ex.value) == message
