---
type: Change
title: Add naive selection
description: Adds the Select stage's first form, which picks the highest-scoring items whose total reading time fits the daily limit.
tags: [selection, reading-time, daily-limit]
status: approved
generated: { by: "claude-code/claude-opus-5-5", at: "2026-12-05T17:05:04" }
---
# Summary

Covers roadmap PR 15 (US-F2 AC1): `SelectItems` takes scored items and returns the highest-scoring ones, highest first, whose total reading time fits the daily limit. The profile's limit wins over the configured one.

# Contents

- **`src/DailyBriefing/selection.py`**: `SelectItems(scores, profile, settings)`.
  - The limit is `profile.daily_limit_minutes` when set, otherwise `settings.daily_limit_minutes`.
  - An item too long for the remaining time is skipped, so shorter, lower-scoring items can still fill it.
  - Equally scored items keep the order in which they were found.
- **`tests/conftest.py`**: adds the `make_item` fixture, replacing the per-module `_CreateItem` helpers.
- **`tests/fixture_finder_test.py`**, **`tests/fixture_scorer_test.py`**: use `make_item`.
- **`tests/selection_test.py`**: covers score ordering, stable ties, the configured limit, and the profile limit overriding it while skipping long items.
- **`docs/ROADMAP.md`**: roadmap PR 15 set to `Done (#14)`.

# Rationale

The `build` command (roadmap PR 18) needs a Select stage to produce a first end-to-end digest. A greedy pass by score is the smallest selection that honors the daily limit; category balance (US-F3), score thresholds (US-F4), fixed topics (US-B3), and tolerance (US-F2 AC2) are deferred to later roadmap PRs.

Skipping, rather than stopping at, an item that does not fit uses the reader's available time more fully.

# Consequences

- Selection ignores categories, thresholds, and tolerance until later PRs replace this logic.
- Items are keys of the scores mapping, so `Item` must remain hashable.
