# 0001. CLI framework

Status: Accepted · Date: 2026-12-05 · Stories: US-A1, US-O1, US-O2

## Context

The command-line interface is the single entry point for every operation and query ([architecture §7](../ARCHITECTURE.md#7-interfaces)). It must support:

- Nested subcommands covering profile view and edit, domain status, explanations, event log, plug-in list, build, and sync (US-O1 AC1).
- Predictable arguments, help text, and exit codes, so an assistant front end can be layered on it without core changes (US-O2 AC1).
- In-process testing under pytest, to keep coverage at or above the configured threshold.
- The project's Python 3.15 baseline and its strict type checking (ty, ruff with all rules).

The maintainer's existing tooling, including dev dependencies of this repository (dbrownell-common, AutoGitSemVer), already uses Typer.

## Options

| Option        | Reuse or build | Fit                                                                                                          | Gaps                                                                                              |
| ------------- | -------------- | ------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------- |
| argparse      | Reuse (stdlib) | No dependency; subcommands supported.                                                                        | Untyped parse results; subcommand wiring and dispatch are manual; no test runner.                 |
| Click         | Reuse          | Mature; nested command groups; `CliRunner` for in-process tests.                                             | Parameter types are declared in decorators, repeating information already in function signatures. |
| Typer         | Reuse          | Built on Click; parameters derived from type hints; inherits `CliRunner` and command groups; formatted help. | Pre-1.0 versioning, so minor releases can break; pulls in Click and Rich.                         |
| Cyclopts      | Reuse          | Parameters derived from type hints and docstrings.                                                           | Smaller user base; not used elsewhere in the maintainer's tooling.                                |
| Custom parser | Build          | Full control.                                                                                                | Rebuilds parsing, help, and dispatch that every option above already provides.                    |

## Decision

Typer. Commands are plain typed functions, so the CLI layer stays thin and its signatures are checked by the same type checker as the core. No gap requires building a parser.

## Consequences

- Each command is testable both as a function and through `typer.testing.CliRunner`.
- Typer, Click, and Rich become runtime dependencies; the lock file pins exact versions, and upgrades are reviewed for breaking changes while Typer remains pre-1.0.
- Machine-readable output for front ends (US-O2) is the project's responsibility; the framework does not provide it.
- Revisit if Typer stops being maintained, a release drops support for the project's Python version, or command start-up time becomes a problem for scheduled runs (US-L1).
