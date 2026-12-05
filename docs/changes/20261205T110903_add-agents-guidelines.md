---
type: Change
title: Add AGENTS.md coding-agent guidelines
description: Adds AGENTS.md, which defines the conventions AI coding agents must follow in this repository.
tags: [agents, conventions, documentation]
status: stable
generated: { by: "claude-code/claude-opus-5-5", at: "2026-12-05T11:09:03" }
---
# Summary

Adds `AGENTS.md` at the repository root. It sets the rules that AI coding agents follow when they plan, write, test and document code in this project.

# Contents

- **File format**: new content uses the line endings of the surrounding file or repository.
- **Architecture**: DRY, SOLID, least code possible, and no changes to the system under test while writing tests.
- **Documentation**: short comments that explain why, not what. Files in `docs/changes` are written only by the `prepare-pr` skill.
- **Static analysis**: do not suppress linter errors. Fix them, or ask a human.
- **Testing**: each test checks a distinct behavior, shared setup goes in fixtures, and string assertions compare whole strings.
- **Python**: run tasks with `uv`, use `PascalCase` for classes and functions and `snake_case` for variables, use `object` instead of `Any`, no `from __future__ import annotations`, manage dependencies with `uv add`, run tests with `uv run pytest`, do not test private members, and follow a fixed import order.

# Rationale

The repository was just created from a template and has no implementation yet. Setting the agent conventions before any code is written keeps generated code consistent with the maintainer's style from the first commit, and avoids rework later.
