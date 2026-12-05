---
type: Change
title: Add fixed stand-in scorer
description: Adds the scorer hook specification and a built-in fixture scorer plug-in that returns configured scores, so selection can be tested deterministically without AI-based scoring.
tags: [plugins, scorer, fixture, testing, offline]
status: approved
generated: { by: "claude-code/claude-opus-5-5", at: "2026-12-05T16:53:33" }
---
# Summary

Covers roadmap PR 14 (US-N4 AC1): the core gains `ScorerSpec`, the hook every scorer plug-in implements, and ships `fixture_scorer`, a plug-in that returns scores taken from its settings. `Item` gains a required `summary` field, which the fixture scorer uses as its lookup key.

# Contents

- **`src/DailyBriefing/scorer.py`**: `ScorerSpec` with `ScoreItems(items, settings)`, returning one score from 0 (irrelevant) to 1 (most relevant) per item, in order.
- **`src/DailyBriefing/plugin_registry.py`**: registers `ScorerSpec` alongside `PluginSpec` and `FinderSpec`.
- **`src/DailyBriefing/plugins/fixture_scorer.py`**: the fixture scorer plug-in.
  - `Settings` holds a default `score` (0.5) and a `scores` mapping keyed by item summary.
  - Scores must be numbers from 0 to 1; booleans and NaN are rejected.
  - Always reports itself available.
- **`pyproject.toml`**: registers `fixture_scorer` in the `DailyBriefing.plugins` entry-point group.
- **`src/DailyBriefing/item.py`**: adds the required, non-empty `summary` field.
- **`tests/fixture_scorer_test.py`**: covers installation, scoring by summary with a default, default settings, and invalid settings.
- **`tests/item_test.py`**, **`tests/fixture_finder_test.py`**: supply `summary`; the fixture finder installation test no longer assumes it is the only installed plug-in.
- **`docs/ROADMAP.md`**: roadmap PR 14 set to `Done (#13)`.

# Rationale

Selection (roadmap PR 15) needs scored items to exercise, and tests must control which items score highest without network access or an AI service (US-N4 AC1). A scorer returning configured values satisfies both and validates the scorer contract and entry-point registration with a real plug-in.

Scores are keyed by summary because a summary is a short, text-only description of every item, so scorers need not read every content format.

# Consequences

- Every `Item`, including those in fixture files, must now provide a non-empty `summary`.
- The core package installs two plug-ins; tests must not assume a single installed plug-in.
- Scorer plug-ins receive their settings as a `Loadable` and must accept `None` when they declare no settings.
