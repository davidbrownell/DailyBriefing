---
type: Change
title: Add fixture finder reading candidates from a local file
description: Adds the finder hook specification and a built-in fixture finder plug-in that reads candidate items from a local TOML, YAML, or JSON file, so builds and tests run without network access.
tags: [plugins, finder, fixture, testing, offline]
status: approved
generated: { by: "claude-code/claude-opus-5-5", at: "2026-12-05T16:36:32" }
---
# Summary

Covers roadmap PR 13 (US-N4): the core gains `FinderSpec`, the hook every finder plug-in implements, and ships `fixture_finder`, the first plug-in, which returns candidates for a topic from a local file filtered to a publication window. `FreezeSequence` moved from `profile.py` into shared validation because the fixture model reuses it.

# Contents

- **`src/DailyBriefing/finder.py`**: `FinderSpec` with `FindItems(topic, start, end, settings)`, returning candidates published in the half-open window `[start, end)`.
- **`src/DailyBriefing/plugin_registry.py`**: registers `FinderSpec` alongside `PluginSpec`.
- **`src/DailyBriefing/plugins/fixture_finder.py`**: the fixture finder plug-in.
  - `Settings` holds the fixture file path; `Fixture` and `FixtureTopic` model the file's contents.
  - Topic names match case-insensitively; the file is re-read on every call so edits apply at the next build.
  - Always reports itself available; a missing or invalid file is reported by `FindItems`.
- **`pyproject.toml`**: registers `fixture_finder` in the `DailyBriefing.plugins` entry-point group.
- **`src/DailyBriefing/impl/validation.py`**: `FreezeSequence`, moved from `profile.py` (previously `_FreezeSequence`).
- **`src/DailyBriefing/item.py`**: `Item` derives from `Loadable` so fixture files can contain items.
- **`tests/fixture_finder_test.py`**: covers installation, window and topic filtering, unknown topics, invalid fixtures, and invalid settings.
- **`tests/plugin_registry_test.py`**: `test_NoPluginsInstalled` now clears installed entry points, since the package itself provides a plug-in.
- **`docs/ROADMAP.md`**: roadmap PR 13 set to `Done (#12)`.

# Rationale

Builds and tests must be repeatable without network access or credentials (US-N4), and the later pipeline stages (scoring, selection, rendering) need a finder to exercise end to end before any network finder exists. A file-backed finder satisfies both and validates the finder contract and the entry-point registration path with a real plug-in.

The window is half-open so that consecutive windows neither drop nor duplicate items. Availability is unconditional because the path comes from settings passed to `FindItems`, not to `CheckAvailability`.

# Consequences

- The core package now always installs one plug-in; tests expecting no plug-ins must clear installed entry points.
- Finder plug-ins receive their settings as a `Loadable` and must accept `None` when they declare no settings.
- Fixture files are re-parsed on every `FindItems` call, once per topic.
