---
type: Change
title: Add configuration service with typed settings
description: Adds a frozen, validated Settings dataclass loadable from TOML, YAML, or JSON, records the settings file format decision, and relaxes the roadmap rule that required decision records to ship in their own PR.
tags: [configuration, settings, toml, yaml, json, decision-record, roadmap]
status: approved
generated: { by: "claude-code/claude-opus-5-5", at: "2026-12-05T12:51:29" }
---
# Summary

Introduces the configuration service (roadmap PR 4, US-O4): typed settings with documented defaults that the operator can override from a TOML, YAML, or JSON file. Decision record 0002 selects the parsers, and ships in the same PR as the code that uses it.

# Contents

- **`src/DailyBriefing/settings.py`**: new frozen, keyword-only `Settings` dataclass with defaults and minimums for `daily_limit_minutes` (US-F2 AC1), `daily_limit_tolerance_percent` (US-F2 AC2), `digest_retention_days` (US-H5 AC1), and `action_mark_validity_days` (US-J2 AC2). `__post_init__` rejects non-integers (including booleans) and values below each minimum. `Settings.Load` selects a parser by file extension (`.toml`, `.yaml`, `.yml`, `.json`), treats an empty YAML file as no overrides, and reports missing files, parse and encoding errors, non-mapping content, unknown setting names, and invalid values with the file path in the message.
- **`tests/settings_test.py`**: covers defaults, each format, every error path, and every minimum.
- **`tests/main_test.py`**: adds the section separator used across the test suite.
- **`docs/decisions/0002-settings-file-formats.md`**: chooses `tomllib`, `json`, and PyYAML `safe_load` over ruamel.yaml, Dynaconf, and custom parsers; indexed in `docs/decisions/README.md`.
- **`docs/ROADMAP.md`**, **`docs/ARCHITECTURE.md`**: decision records now land no later than the PR containing the first code that depends on them, rather than in a separate docs-only PR; the settings file format decision is added to the expected-decisions table. Roadmap PR 4 status set to `Done (#6)`.
- **`pyproject.toml`**, **`uv.lock`**: add `pyyaml` (runtime) and `types-pyyaml` (development).

# Rationale

US-O4 requires every threshold, limit, and default to be configurable without code changes; later stages (digest assembly, retention, action marks) need one validated source for those values. Validation lives in the dataclass so that every format, and direct construction, is checked identically, and unknown names fail loudly so that typos in a hand-written file are not silently ignored. The operator writes settings by hand, so all three common formats are accepted using stdlib parsers where available and PyYAML's `safe_load` to avoid executing file content.

Separate docs-only PRs for decision records added review overhead without adding reviewability, since a decision is easiest to judge next to the code that applies it; the roadmap and architecture rules were relaxed accordingly.
