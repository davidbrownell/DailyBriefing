# 0005. Plug-in discovery

Status: Accepted · Date: 2026-12-05 · Stories: US-A1, US-A3, US-N1, US-N2

## Context

Everything that talks to the outside world, or that has more than one interchangeable implementation, is a plug-in ([architecture §3](../ARCHITECTURE.md#3-core-and-plug-ins)). The core must find plug-ins at run time and call them through documented contracts:

- A new plug-in can be added and used with no core code changes (US-N1 AC1).
- Each plug-in provides an availability check and declares its configuration and credential needs (US-N1 AC2).
- With every device-specific plug-in removed, the core still builds and its tests still pass (US-A3 AC2).
- The operator can list installed plug-ins and whether each is available (US-N2).
- One plug-in that fails to load must not stop a run or hide the others ([architecture §1](../ARCHITECTURE.md#1-principles)).
- Some plug-in types are called on every enabled plug-in, such as finders; others on one chosen by configuration, such as the scorer ([architecture §3.2](../ARCHITECTURE.md#32-plug-in-types)).
- Plug-ins are Python code installed alongside the core under the project's Python 3.15 baseline and strict type checking.

## Options

| Option                                 | Reuse or build | Fit                                                                                                                                                                    | Gaps                                                                                                                                       |
| -------------------------------------- | -------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| pluggy                                 | Reuse          | Hook specifications as the contract; checks each implementation's arguments at registration; calls every plug-in or a chosen subset; entry-point loading; mature (pytest, tox). | Its entry-point loader stops at the first plug-in that fails; implementations of unspecified hooks are accepted; hook results are untyped. |
| Entry points (`importlib.metadata`)    | Reuse (stdlib) | No dependency; the packaging standard for discovery.                                                                                                                   | Discovery only: contracts, signature checks, and calling every plug-in or a subset must be built.                                          |
| stevedore                              | Reuse          | Named-driver and extension managers over entry points.                                                                                                                 | No contract checking; contracts must be built as classes.                                                                                  |
| Namespace package scanning (`pkgutil`) | Reuse (stdlib) | No dependency; any module placed in the namespace is found.                                                                                                            | Every module in the namespace is imported to find out what it provides; naming collisions go unnoticed; contracts must be built.          |
| Import paths listed in configuration   | Build          | Explicit; loose files work.                                                                                                                                            | Installing a plug-in also requires editing configuration; listing installed plug-ins is impossible.                                        |

## Decision

pluggy. Contracts are hook specifications under the project name `DailyBriefing`; a plug-in is a module or object whose methods carry `@hookimpl`. Plug-ins register as entry points in the group `DailyBriefing.plugins`, and each entry point's name is the plug-in's name. Plug-ins shipped with the core register the same way, in the project's own `pyproject.toml`, so the core has no list of them.

Three gaps are closed in the registry rather than by building a discovery mechanism:

- Entry points are loaded one at a time instead of through `load_setuptools_entrypoints`, so a plug-in that fails to load is reported with the reason and the others still load.
- A plug-in that implements a hook with no specification, such as a misspelled hook, or that does not implement the availability check, is rejected.
- A name registered more than once is rejected, because plug-ins are chosen by name.

## Consequences

- Installing or uninstalling a distribution adds or removes its plug-ins; no core or configuration change is needed.
- Each plug-in type adds its own hook specifications; calling a hook on every plug-in, or on the available ones only, needs no further code.
- Hook results are untyped, so the core validates or casts what plug-ins return.
- Plug-ins in development must be installed, for example in editable mode, before they are found.
- Every plug-in is imported at discovery, so a slow import slows every command that discovers plug-ins.
- Revisit if plug-ins must be loaded from loose files, or if pluggy's untyped results cause defects that typed contract classes would prevent.
