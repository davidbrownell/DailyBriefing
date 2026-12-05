# 0002. Settings file formats

Status: Accepted · Date: 2026-12-05 · Stories: US-A1, US-O4

## Context

Every threshold, limit, and default must be configurable without code changes (US-O4), through typed settings with documented defaults ([architecture §5](../ARCHITECTURE.md#5-shared-services)). The operator writes the settings file by hand, so it should be in a format the operator already uses. TOML, YAML, and JSON are all supported.

Constraints:

- Settings are read, never written, by the tool.
- Parsing must not run code or build arbitrary objects from file content.
- Validation is the same for every format: the parser returns a mapping, and the core checks names, types, and ranges.
- The project's Python 3.15 baseline and its strict type checking (ty, ruff with all rules).

## Options

| Option                             | Reuse or build | Fit                                                                            | Gaps                                                                                                |
| ---------------------------------- | -------------- | ------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------- |
| `tomllib` (TOML)                   | Reuse (stdlib) | No dependency; returns plain mappings.                                         | Read-only.                                                                                          |
| `json` (JSON)                      | Reuse (stdlib) | No dependency; returns plain mappings.                                         | No comments, so defaults and their reasons cannot be annotated in the file.                         |
| PyYAML `safe_load` (YAML)          | Reuse          | Widely used; `safe_load` builds only plain values; typed through stub package. | Implements YAML 1.1, so unquoted values such as `no` parse as booleans; C speed-up is optional.     |
| ruamel.yaml (YAML)                 | Reuse          | YAML 1.2; round-trip editing that keeps comments.                              | Round-trip editing is not needed; larger API; no bundled type information for its default loader.   |
| Configuration framework (Dynaconf) | Reuse          | Reads all three formats; layers environment variables and several files.       | Brings its own validation and layering model, duplicating the core's typed settings; larger surface. |
| Custom parsers                     | Build          | Full control.                                                                  | Rebuilds parsers that every option above already provides.                                          |

## Decision

`tomllib` for TOML, `json` for JSON, and PyYAML `safe_load` for YAML. The format is chosen by file extension: `.toml`, `.yaml` or `.yml`, and `.json`. Every parser yields a mapping that the core validates in one place. No gap requires building a parser.

## Consequences

- PyYAML becomes a runtime dependency and its type stubs a development dependency.
- YAML 1.1 surprises, such as `no` read as `false`, are caught by type validation rather than silently accepted.
- An unrecognized extension is an error, not a guess.
- Revisit if the tool must write settings back while preserving comments (e.g. a settings page, US-O3), or if the profile file format decision selects a different YAML library, so that one is used for both.
