---
type: Change
title: Mirror plug-in tests to source layout
description: Moves the plug-in tests into tests/plugins so the test tree mirrors src/DailyBriefing.
tags: [tests, layout, plugins]
status: approved
generated: { by: "claude-code/claude-opus-5-5", at: "2026-12-05T17:10:33" }
---
# Summary

Moves the tests for `src/DailyBriefing/plugins/` from the top of `tests/` into a matching `tests/plugins/` package. Test content is unchanged.

# Contents

- **`tests/fixture_finder_test.py`** → **`tests/plugins/fixture_finder_test.py`**: moved without modification.
- **`tests/fixture_scorer_test.py`** → **`tests/plugins/fixture_scorer_test.py`**: moved without modification.
- **`tests/plugins/__init__.py`**: empty; makes `tests/plugins` a package.

# Rationale

A module at `src/DailyBriefing/<subpackage>/<name>.py` is tested in `tests/<subpackage>/<name>_test.py`. The plug-in tests had been placed flat in `tests/`, which broke that convention and made the test for a given module harder to locate as more plug-ins are added.

# Consequences

- Future plug-in tests belong in `tests/plugins/`.
- Shared fixtures remain in `tests/conftest.py`, which pytest applies to the subdirectory.
