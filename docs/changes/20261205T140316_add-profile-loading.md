---
type: Change
title: Add profile loading with fallback to the last valid profile
description: Records the profile file format decision and adds a loader that reads the reader-edited profile on every build, reports invalid files clearly, and falls back to the last valid profile.
tags: [profile, loading, file-format, fallback, state-store, decision-record, refactor]
status: approved
generated: { by: "claude-code/claude-opus-5-5", at: "2026-12-05T14:03:16" }
---
# Summary

Covers roadmap PRs 8 and 9 (US-A1, US-B2): a decision record selecting the same TOML, YAML, and JSON formats for the profile as for settings, and `LoadProfile`, which reads the profile file on every call and, when the file is missing or invalid, returns the last valid profile from the state store along with the reason the file was rejected. File parsing and validation previously private to `Settings` moved into a shared `Loadable` base so that settings and profile use one parsing path.

# Contents

- **`docs/decisions/0004-profile-file-format.md`**: new decision record. Compares reusing the settings formats, YAML only (PyYAML), YAML with ruamel.yaml, TOML only, and a custom format; selects the settings formats through one shared parsing function, with the last valid profile stored as JSON-encoded fields.
- **`docs/decisions/README.md`**: removes the hand-maintained index of records.
- **`src/DailyBriefing/impl/loadable.py`**: new `Loadable` base for frozen dataclasses.
  - `Load(path)` selects a parser by extension, reports missing files, parse errors, and validation errors prefixed with the path.
  - `FromMapping(values)` rejects non-mappings, unknown fields, and missing required fields, recursing into nested item lists declared with `nested=(field, type)` and naming locations such as `categories[0].topics[1]`.
- **`src/DailyBriefing/profile.py`**: `Topic`, `Category`, and `Profile` derive from `Loadable`; `Category` and `Profile` declare their nested lists.
- **`src/DailyBriefing/profile_loader.py`**: new `LoadProfile` and `LoadedProfile`. A valid file replaces the stored last valid profile; an invalid or missing file falls back to it, or re-raises when none is stored.
- **`src/DailyBriefing/settings.py`**: `Settings` derives from `Loadable`; its own `Load` and parser table are removed.
- **`tests/impl/loadable_test.py`**: covers loading nested content in each format, defaults, empty YAML, missing paths, unsupported extensions, parse and encoding errors, and structural errors with locations.
- **`tests/profile_loader_test.py`**: covers a valid file, fallback after an invalid or deleted file, and the error when no valid profile was ever stored.
- **`tests/settings_test.py`**: file-format tests moved to `loadable_test.py`; settings-specific behavior remains.
- **`docs/ROADMAP.md`**: roadmap PRs 8 and 9 set to `Done (#9)`.

# Rationale

The reader edits the profile by hand, so the format must be familiar, comment-friendly where possible, and safe to parse. Settings already accept TOML, YAML, and JSON through safe parsers; reusing them avoids a second dependency and gives both files the same extension handling and error messages. ruamel.yaml is deferred because round-trip editing is not needed until the tool writes the profile.

Reading the file on every call makes edits take effect at the next build (US-B2 AC1). Storing the last valid profile's fields, rather than the file text, in the state store lets a build continue with a known-good profile after a bad edit, independent of the file's format, while still surfacing why the file was rejected (US-B2 AC2).

The decision record and implementation ship together because the record is small and the code is its direct consequence.

# Consequences

- The tool reads the profile but never writes it.
- YAML 1.1 surprises, such as `no` read as `false`, are rejected by the domain model's type validation.
- Revisit the YAML library when a profile edit command (US-O1) or settings page (US-O3) must preserve the reader's comments; settings would move with it.
