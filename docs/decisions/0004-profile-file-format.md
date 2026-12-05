# 0004. Profile file format

Status: Accepted · Date: 2026-12-05 · Stories: US-A1, US-B1, US-B2

## Context

The reader describes their interests in a profile file that they edit by hand, without special tools (US-B2). The file holds nested data: categories, each with an allotment and a list of topics, each topic with a weight and optional search terms (US-B1 AC1).

Constraints:

- Changes take effect at the next build (US-B2 AC1).
- An invalid file is rejected with a clear message, and the last valid profile is used instead (US-B2 AC2).
- Parsing must not run code or build arbitrary objects from file content.
- The settings file already supports TOML, YAML, and JSON through [0002](0002-settings-file-formats.md); a second set of formats or parsers adds learning and maintenance cost.
- Profile history and rollback (US-B5) and a profile edit command (US-O1) are later stories; neither is implemented yet.

## Options

| Option                                      | Reuse or build | Fit                                                                                       | Gaps                                                                                                 |
| ------------------------------------------- | -------------- | ----------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| Same formats and parsers as settings (0002) | Reuse          | No new dependency; one parsing path; the reader picks the format they know.               | Three formats to document; JSON has no comments; TOML nests lists of tables less readably than YAML. |
| YAML only (PyYAML `safe_load`)              | Reuse          | Readable nesting; comments; already a dependency.                                         | Differs from settings for no functional gain; YAML 1.1 surprises such as `no` read as `false`.        |
| YAML with ruamel.yaml                       | Reuse          | YAML 1.2; round-trip editing that keeps the reader's comments, useful for an edit command. | A second YAML library; round-trip editing is not yet needed.                                         |
| TOML only (`tomllib`)                       | Reuse (stdlib) | No dependency; comments.                                                                  | Nested lists of topics within categories need verbose `[[categories.topics]]` tables.                |
| Custom format                               | Build          | Full control.                                                                             | Rebuilds parsing that every option above already provides.                                           |

## Decision

The same formats and parsers as settings: TOML, YAML, and JSON, chosen by file extension through one shared parsing function. The parsed mapping is validated against the domain model; unknown and missing fields are reported with their location, such as `categories[0].topics[1]`. The last valid profile is stored in the state store as the profile's fields, encoded as JSON, so the fallback does not depend on the file's format. No gap requires building a parser.

## Consequences

- Settings and profile share one parsing function, so their extension handling and error messages are the same.
- The profile is read, never written, by the tool.
- YAML 1.1 surprises are caught by the domain model's type validation rather than silently accepted.
- Revisit when the tool must write the profile while preserving the reader's comments (a profile edit command, US-O1, or a settings page, US-O3); ruamel.yaml is the likely replacement for YAML, and settings would move with it.
