---
type: Change
title: Add plug-in discovery, contracts, and registry
description: Records the pluggy-based plug-in discovery decision and adds the shared plug-in hook contract, an entry-point registry that isolates failing plug-ins, and a `plugins list` command.
tags: [plugins, pluggy, registry, entry-points, cli, decision-record]
status: approved
generated: { by: "claude-code/claude-opus-5-5", at: "2026-12-05T16:21:15" }
---
# Summary

Covers roadmap PRs 11 and 12 (US-A1, US-N1, US-N2): decision record 0005 selects pluggy with entry points in the group `DailyBriefing.plugins`, and the core gains the hooks every plug-in shares, a registry that discovers installed plug-ins, and a `plugins list` command that reports each plug-in's availability. `Loadable` moved out of `impl` because plug-ins now return it from a public hook.

# Contents

- **`docs/decisions/0005-plugin-discovery.md`**: compares pluggy, stdlib entry points, stevedore, namespace scanning, and configured import paths; chooses pluggy and lists the three gaps the registry closes.
- **`src/DailyBriefing/plugin.py`**: `hookspec`/`hookimpl` markers and `PluginSpec` with `CheckAvailability` (required), `DeclareSettings`, and `DeclareCredentials`.
- **`src/DailyBriefing/plugin_registry.py`**: `DiscoverPlugins` loads entry points one at a time and records per-plug-in failures; `PluginRegistry.CheckAvailability` runs one plug-in's check and converts a raised exception into a reason.
  - Rejects plug-ins that fail to import, implement unspecified hooks, omit `CheckAvailability`, or have hook arguments absent from the specification.
  - Rejects every plug-in sharing a name registered more than once.
- **`src/DailyBriefing/__main__.py`**: adds `plugins list`, printing each plug-in as available, unavailable with a reason, or failed to load with a reason.
- **`src/DailyBriefing/loadable.py`**: moved from `impl/loadable.py`; `profile.py`, `settings.py`, and its test updated to the new path.
- **`tests/conftest.py`**: `make_plugin` and `install_plugins` fixtures that replace installed entry points.
- **`tests/plugin_registry_test.py`**, **`tests/main_test.py`**: cover registration, each failure kind, duplicate names, availability results, and the command output.
- **`pyproject.toml`**, **`uv.lock`**: add the `pluggy` dependency.
- **`docs/ROADMAP.md`**: roadmap PRs 11 and 12 set to `Done (#11)`.

# Rationale

A new plug-in must be usable without core code changes (US-N1 AC1), and the operator must be able to see which plug-ins are installed and usable (US-N2). pluggy provides contracts as hook specifications, argument checking at registration, and calling every plug-in or a chosen one, which would otherwise have to be built; entry points are the packaging standard for discovery, so installing a distribution is enough to add its plug-ins.

The registry loads entry points individually because pluggy's own loader stops at the first failure, and one broken plug-in must not stop a run or hide the others. Unspecified hooks are rejected because pluggy silently accepts them, so a misspelled hook would otherwise never be called. Duplicate names are rejected because plug-ins are selected by name and either choice would be arbitrary.

# Consequences

- Plug-ins, including those shipped with the core, register through `pyproject.toml` entry points; plug-ins under development must be installed, for example in editable mode.
- Hook results are untyped, so the core must validate or cast what plug-ins return.
- Every command that discovers plug-ins imports all of them, so a slow plug-in import slows those commands.
- Each future plug-in type adds its own hook specifications to the registry.
