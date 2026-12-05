---
type: Change
title: Add CLI framework decision record
description: Adds decision record 0001 selecting Typer as the CLI framework and marks roadmap PR 2 done; links PR numbers in the roadmap and drops the per-PR GitHub issue rule.
tags: [decision-records, cli, typer, roadmap, documentation]
status: approved
generated: { by: "claude-code/claude-opus-5-5", at: "2026-12-05T12:18:19" }
---
# Summary

Records the choice of Typer as the command-line framework (roadmap PR 2, US-A1) and updates the roadmap's progress-tracking conventions.

# Contents

- **`docs/decisions/0001-cli-framework.md`**: compares argparse, Click, Typer, Cyclopts, and a custom parser against the CLI requirements (nested subcommands, predictable arguments and exit codes, in-process testing, Python 3.15 and strict type checking). Selects Typer; lists consequences for dependencies, testing, machine-readable output, and revisit triggers.
- **`docs/decisions/README.md`**: adds 0001 to the record index.
- **`docs/ROADMAP.md`**:
  - PR 2 status set to `Done (#4)`.
  - Status entries now link to the pull request on GitHub; PR 1's entry is converted to the same form.
  - The traceability rule no longer requires each PR to link a GitHub issue.

# Rationale

The CLI is the single entry point for every operation (architecture §7), and roadmap PR 3 builds the entry point, so its framework is decided first, per the "decisions just in time" rule. Typer derives parameters from type hints, keeping the CLI layer thin and type-checked, provides `CliRunner` for in-process tests, and is already used in the maintainer's tooling. Linked status entries make completed work navigable from the roadmap. The roadmap table already tracks each PR, so separate GitHub issues would duplicate that tracking.
