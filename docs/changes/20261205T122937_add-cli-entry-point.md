---
type: Change
title: Add CLI entry point with --version
description: Replaces the scaffolding sample files with a Typer-based CLI entry point exposing --version, registers console scripts, and marks roadmap PR 3 done.
tags: [cli, typer, entry-point, scaffolding, roadmap]
status: approved
generated: { by: "claude-code/claude-opus-5-5", at: "2026-12-05T12:29:37" }
---
# Summary

Establishes the command-line entry point (roadmap PR 3, US-O1) on the Typer framework selected in decision record 0001, and removes the project-template sample code.

# Contents

- **`src/DailyBriefing/__main__.py`**: new Typer app with `no_args_is_help=True` and an eager `--version` option that prints `DailyBriefing v<version>` and exits. Runnable via `python -m DailyBriefing`.
- **`src/DailyBriefing/__init__.py`**: adds `APP_NAME`, shared by the version lookup and the CLI output.
- **`pyproject.toml`**: adds the `typer` dependency and registers `DailyBriefing` and `dailybriefing` console scripts.
- **`tests/main_test.py`**: verifies `--version` output and exit code in-process with `CliRunner`.
- **Removed**: `src/DailyBriefing/UvScaffolding_sample_file.py` and `tests/UvScaffolding_sample_file_test.py`.
- **`uv.lock`**: updated for the new dependency.
- **`docs/ROADMAP.md`**: PR 3 status set to `Done (#5)`.

# Rationale

The CLI is the single entry point for every operation (architecture §7), so subsequent roadmap PRs need a place to attach subcommands. `--version` is the smallest command that proves the entry point, packaging, and in-process test harness work end to end. The scaffolding sample files carried no project behavior and would otherwise count toward coverage and confuse readers. Both console-script casings are registered so the command works regardless of how it is typed on case-sensitive file systems.
