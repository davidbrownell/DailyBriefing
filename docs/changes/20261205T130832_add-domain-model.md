---
type: Change
title: Add profile domain model
description: Adds frozen, validated Topic, Category, and Profile dataclasses that describe the reader's interests without any file IO.
tags: [domain-model, profile, topic, category, validation]
status: approved
generated: { by: "claude-code/claude-opus-5-5", at: "2026-12-05T13:08:32" }
---
# Summary

Introduces the profile domain model (roadmap PR 5, US-B1 AC1): the reader's interests as categories of weighted topics, plus an optional daily reading limit. The model validates itself on construction and performs no file IO; loading a profile from disk is deferred to a later roadmap item.

# Contents

- **`src/DailyBriefing/profile.py`**: new frozen, keyword-only dataclasses.
  - `Topic`: `name`, `weight` (positive and finite; booleans rejected), and optional `search_terms` (US-B1 AC1).
  - `Category`: `name`, `allotment_minutes` (at least 1), and `topics`; an empty topic list means the category's default topics apply.
  - `Profile`: at least one category and an optional `daily_limit_minutes`; `None` means the configured default applies (US-F2 AC1).
  - Names and search terms must be non-empty strings without leading or trailing whitespace. Topic names are unique within a category and category names are unique within a profile, ignoring case. Sequence fields accept lists or tuples (bare strings and other iterables are rejected) and are stored as tuples.
- **`tests/profile_test.py`**: covers defaults, a valid profile, list-to-tuple conversion, and every validation error with its full message.
- **`docs/ROADMAP.md`**: roadmap PR 5 status set to `Done (#7)`.

# Rationale

Later stages (profile loading, scoring, digest assembly) need one trusted representation of the reader's interests. Validating in `__post_init__` guarantees that every instance is valid regardless of how it was built, so a future file loader only has to translate the file into these types and surface their error messages (US-B2 AC2). Keeping file IO out of the model lets the profile file format be chosen by its own decision record (roadmap PR 8) without changing the model.

Sequences are stored as tuples so that frozen instances stay immutable and hashable. Exact type checks reject booleans as numbers and strings as sequences, which would otherwise pass silently. Whitespace is rejected in names so that padded duplicates cannot bypass the case-insensitive uniqueness checks.
