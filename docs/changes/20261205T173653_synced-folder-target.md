---
type: Change
title: Add synced-folder delivery target
description: Adds the delivery-target hook specification and a synced_folder_target plug-in that writes rendered files into an existing folder.
tags: [delivery, plugins, sync]
status: approved
generated: { by: "claude-code/claude-opus-5-5", at: "2026-12-05T17:36:53" }
---
# Summary

Covers roadmap PR 17 (US-I1): a `DeliveryTargetSpec` hook for delivery-target plug-ins and the `synced_folder_target` plug-in, which writes a renderer's files into an existing folder that a sync client copies to devices (US-I1 AC2).

# Contents

- **`src/DailyBriefing/delivery_target.py`**: `DeliveryTargetSpec.DeliverFiles(files, settings)` takes files by relative path, as `RenderDigest` returns them, and raises when delivery fails.
- **`src/DailyBriefing/plugin_registry.py`**: registers `DeliveryTargetSpec`.
- **`src/DailyBriefing/plugins/synced_folder_target.py`**: the target.
  - `Settings.path` names the folder; an empty path is rejected.
  - A missing folder, or a path that is a file, raises `FileNotFoundError` rather than creating the folder.
  - Relative paths resolving outside the folder, or to the folder itself, raise `ValueError`.
  - Each file is written to a hidden temporary sibling and renamed over the destination; the temporary file is removed on failure.
- **`pyproject.toml`**: registers the `synced_folder_target` entry point.
- **`tests/plugins/synced_folder_target_test.py`**: covers discovery, replacement of existing files, subfolders, temporary-file cleanup, folder errors, path escapes, and settings validation.
- **`docs/ROADMAP.md`**: roadmap PR 17 set to `Done (#17)`.

# Rationale

The `build` command (roadmap PR 18) needs a delivery target to place a first end-to-end digest where devices can read it. A synced folder needs no network code or credentials. Creating a missing folder would hide the digest when a drive is unmounted or the path is mistyped, so the folder must already exist. Writing and renaming prevents sync clients from copying a partly written file.

# Consequences

- Delivery is not transactional across files: a failure partway leaves earlier files written.
- Old digests are never removed; retention is left to the user or a later change.
- Other targets (e.g. e-mail, cloud APIs) implement the same `DeliverFiles` hook.
