# noqa: CPY001

import math

from collections.abc import Callable

import pytest

from DailyBriefing.profile import Category, Profile, Topic


# Typed loosely so that tests can pass values of the wrong type to the runtime validation.
_UncheckedTopic: Callable[..., Topic] = Topic
_UncheckedCategory: Callable[..., Category] = Category
_UncheckedProfile: Callable[..., Profile] = Profile


# ----------------------------------------------------------------------
def _CreateTopic(**kwargs: object) -> Topic:
    return _UncheckedTopic(**({"name": "Seahawks", "weight": 1.0} | kwargs))


# ----------------------------------------------------------------------
def _CreateCategory(**kwargs: object) -> Category:
    return _UncheckedCategory(**({"name": "Local Sports", "allotment_minutes": 10} | kwargs))


# ----------------------------------------------------------------------
def test_Defaults():
    topic = _CreateTopic()
    category = _CreateCategory(topics=(topic,))
    profile = Profile(categories=(category,))

    assert topic.search_terms == ()
    assert _CreateCategory().topics == ()
    assert profile.daily_limit_minutes is None


# ----------------------------------------------------------------------
def test_ValidProfile():
    topics = (
        Topic(name="Seahawks", weight=2, search_terms=("Seattle Seahawks", "NFL")),
        Topic(name="Mariners", weight=0.5),
    )
    categories = (
        Category(name="Local Sports", allotment_minutes=15, topics=topics),
        Category(name="News", allotment_minutes=30),
    )

    profile = Profile(categories=categories, daily_limit_minutes=45)

    assert profile.categories == categories
    assert profile.categories[0].topics == topics
    assert profile.daily_limit_minutes == 45


# ----------------------------------------------------------------------
def test_ListsStoredAsTuples():
    topic = Topic(name="Seahawks", weight=1, search_terms=["Seattle Seahawks", "NFL"])
    category = Category(name="Local Sports", allotment_minutes=15, topics=[topic])
    profile = Profile(categories=[category])

    assert topic.search_terms == ("Seattle Seahawks", "NFL")
    assert category.topics == (topic,)
    assert profile.categories == (category,)


# ----------------------------------------------------------------------
@pytest.mark.parametrize(
    ("create", "error_type", "message"),
    [
        (lambda: _CreateTopic(name=1), TypeError, "Topic name must be a string, not 1."),
        (lambda: _CreateTopic(name=" "), ValueError, "Topic name must not be empty."),
        (
            lambda: _CreateTopic(name=" Seahawks "),
            ValueError,
            "Topic name must not have leading or trailing whitespace, not ' Seahawks '.",
        ),
        (
            lambda: _CreateTopic(weight=True),
            TypeError,
            "Topic 'Seahawks': weight must be a number, not True.",
        ),
        (
            lambda: _CreateTopic(weight=0),
            ValueError,
            "Topic 'Seahawks': weight must be positive and finite, not 0.",
        ),
        (
            lambda: _CreateTopic(weight=math.inf),
            ValueError,
            "Topic 'Seahawks': weight must be positive and finite, not inf.",
        ),
        (
            lambda: _CreateTopic(weight=math.nan),
            ValueError,
            "Topic 'Seahawks': weight must be positive and finite, not nan.",
        ),
        (
            lambda: _CreateTopic(search_terms="NFL"),
            TypeError,
            "Topic 'Seahawks': search terms must be a list or tuple, not 'NFL'.",
        ),
        (
            lambda: _CreateCategory(topics={_CreateTopic()}),
            TypeError,
            "Category 'Local Sports': topics must be a list or tuple, not {Topic(name='Seahawks', weight=1.0, search_terms=())}.",
        ),
        (
            lambda: _CreateTopic(search_terms=("NFL", None)),
            TypeError,
            "Topic 'Seahawks': search term must be a string, not None.",
        ),
        (
            lambda: _CreateTopic(search_terms=("",)),
            ValueError,
            "Topic 'Seahawks': search term must not be empty.",
        ),
        (lambda: _CreateCategory(name=None), TypeError, "Category name must be a string, not None."),
        (
            lambda: _CreateCategory(allotment_minutes=1.5),
            TypeError,
            "Category 'Local Sports': allotment must be an integer, not 1.5.",
        ),
        (
            lambda: _CreateCategory(allotment_minutes=0),
            ValueError,
            "Category 'Local Sports': allotment must be at least 1 minute, not 0.",
        ),
        (
            lambda: _CreateCategory(
                topics=(
                    _CreateTopic(name="Seahawks"),
                    _CreateTopic(name="Mariners"),
                    _CreateTopic(name="seahawks"),
                    _CreateTopic(name="Mariners"),
                )
            ),
            ValueError,
            "Category 'Local Sports': topic names must be unique, ignoring case: Mariners, Seahawks, seahawks.",
        ),
        (
            lambda: _UncheckedProfile(categories=None),
            TypeError,
            "Categories must be a list or tuple, not None.",
        ),
        (lambda: Profile(categories=()), ValueError, "A profile must contain at least one category."),
        (
            lambda: Profile(categories=(_CreateCategory(), _CreateCategory(name="LOCAL SPORTS"))),
            ValueError,
            "Category names must be unique, ignoring case: LOCAL SPORTS, Local Sports.",
        ),
        (
            lambda: _UncheckedProfile(categories=(_CreateCategory(),), daily_limit_minutes="60"),
            TypeError,
            "Daily limit must be an integer, not '60'.",
        ),
        (
            lambda: Profile(categories=(_CreateCategory(),), daily_limit_minutes=0),
            ValueError,
            "Daily limit must be at least 1 minute, not 0.",
        ),
    ],
)
def test_Invalid(create: Callable[[], object], error_type: type[Exception], message: str):
    with pytest.raises(error_type) as ex:
        create()

    assert str(ex.value) == message
