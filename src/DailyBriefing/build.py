# noqa: CPY001

"""Connects the stages of a build, from profile to delivered digest (architecture §4.1)."""

lazy from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import cast

lazy from DailyBriefing.configuration import Configuration
from DailyBriefing.digest import Digest, Section
lazy from DailyBriefing.item import Item
from DailyBriefing.plugin_registry import DescribeError
lazy from DailyBriefing.plugin_registry import PluginRegistry
from DailyBriefing.profile_loader import LoadProfile
from DailyBriefing.selection import SelectItems
from DailyBriefing.state_store import StateStore


# ----------------------------------------------------------------------
@dataclass(frozen=True, kw_only=True)
class BuildResult:
    """What a build produced and what went wrong along the way."""

    digest: Digest

    profile_rejection: str | None
    """Why the profile file was rejected in favor of the last valid profile; `None` when the file was used."""  # (US-B2 AC2).

    failures: list[str]
    """Plug-ins that were unavailable or failed, and were skipped so that the build could continue."""


# ----------------------------------------------------------------------
def Build(
    configuration: Configuration,
    registry: PluginRegistry,
    now: datetime,
    *,
    dry_run: bool = False,
) -> BuildResult:
    """Build the digest for `now`'s date and deliver it, unless `dry_run`, to every configured target.

    `now` must include a timezone; it is passed in so that builds are testable.
    Raises when the profile cannot be loaded or the scorer fails, since no digest can be built without them.
    """

    settings = configuration.settings
    failures: list[str] = []

    with StateStore(
        Path(configuration.data_directory) / "state.sqlite3", settings.state_lock_timeout_seconds
    ) as state_store:
        loaded_profile = LoadProfile(Path(configuration.profile), state_store)

    # ----------------------------------------------------------------------
    def CallPlugin(name: str, hook: str, **kwargs: object) -> object:
        reason = registry.CheckAvailability(name)
        if reason is not None:
            msg = f"Unavailable: {reason}"
            raise RuntimeError(msg)

        plugin_settings = registry.LoadSettings(name, configuration.plugins.get(name, {}))
        return registry.CallHook(name, hook, settings=plugin_settings, **kwargs)

    # ----------------------------------------------------------------------

    topics = [topic for category in loaded_profile.profile.categories for topic in category.topics]
    end = now
    start = end - timedelta(hours=settings.search_window_hours)

    # Each item belongs to the first topic that found it, so that it appears in the digest only once.
    topic_indexes: dict[Item, int] = {}

    for index, topic in enumerate(topics):
        for finder in configuration.finders:
            try:
                found = cast(
                    Sequence[Item], CallPlugin(finder, "FindItems", topic=topic, start=start, end=end)
                )
            except Exception as ex:
                failures.append(f"Finder '{finder}': {DescribeError(ex)}")
                continue

            for item in found:
                topic_indexes.setdefault(item, index)

    items = list(topic_indexes)
    scores = (
        cast(Sequence[float], CallPlugin(configuration.scorer, "ScoreItems", items=items)) if items else []
    )

    if len(scores) != len(items):
        msg = f"Scorer '{configuration.scorer}' returned {len(scores)} scores for {len(items)} items."
        raise ValueError(msg)

    selected = SelectItems(dict(zip(items, scores, strict=True)), loaded_profile.profile, settings)

    digest = Digest(
        date=now.date(),
        sections=[
            Section(title=topic.name, items=section_items)
            for index, topic in enumerate(topics)
            if (section_items := [item for item in selected if topic_indexes[item] == index])
        ],
    )

    for renderer in configuration.renderers:
        try:
            files = cast(Mapping[str, bytes], CallPlugin(renderer, "RenderDigest", digest=digest))
        except Exception as ex:
            failures.append(f"Renderer '{renderer}': {DescribeError(ex)}")
            continue

        # A dry run stops after rendering, so that configuration changes can be tested safely.
        if dry_run:  # (US-L4).
            continue

        for target in configuration.delivery_targets:
            try:
                CallPlugin(target, "DeliverFiles", files=files)
            except Exception as ex:
                failures.append(f"Delivery target '{target}': {DescribeError(ex)}")

    return BuildResult(
        digest=digest,
        profile_rejection=loaded_profile.rejection,
        # An unavailable finder fails once for each topic.
        failures=list(dict.fromkeys(failures)),
    )
