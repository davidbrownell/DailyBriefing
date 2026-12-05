# Roadmap

Status: Approved · Requirements baseline: [REQUIREMENTS.md](REQUIREMENTS.md) v0.4 · Architecture: [ARCHITECTURE.md](ARCHITECTURE.md)

Implementation starts as a walking skeleton: one thin, offline path from profile to delivered digest. Later pull requests deepen one stage at a time, and the system works after each one.

This roadmap does not yet schedule every must-have story; those remaining are listed under [Not yet scheduled](#not-yet-scheduled) and will be added in later revisions.

## Pull request rules

1. **One concern per PR:** a refactor or a behavior change. Never mixed.
2. **Size:** roughly 400 changed lines or fewer, excluding tests. Larger work is split along acceptance criteria.
3. **Traceability:** the description names the story and AC IDs it covers (e.g. US-F3 AC1).
4. **Decisions just in time:** a component's [decision record](decisions/README.md) lands no later than the PR containing the first code that uses it; it does not need a PR of its own.
5. **`main` always works:** CI passes, coverage stays at or above the configured threshold, and the CLI runs.
6. **Progress tracking:** each PR sets its own row's status to `Done ([#<PR number>](https://github.com/davidbrownell/DailyBriefing/pull/<PR number>))`. The first row without a status is the next PR.

## Phase 0: Architecture

| #   | Pull request                                       | Stories    | Status                                                             |
| --- | -------------------------------------------------- | ---------- | ------------------------------------------------------------------ |
| 1   | Architecture overview and decision-record template | A1, A3, N1 | Done ([#3](https://github.com/davidbrownell/DailyBriefing/pull/3)) |

## Phase 1: Walking skeleton (offline)

| #   | Pull request                                                        | Stories      | Status                                                               |
| --- | ------------------------------------------------------------------- | ------------ | -------------------------------------------------------------------- |
| 2   | Decision record: CLI framework                                      | A1           | Done ([#4](https://github.com/davidbrownell/DailyBriefing/pull/4))   |
| 3   | Remove scaffolding sample files; CLI entry point with `--version`   | O1           | Done ([#5](https://github.com/davidbrownell/DailyBriefing/pull/5))   |
| 4   | Configuration service: typed settings with documented defaults      | O4           | Done ([#6](https://github.com/davidbrownell/DailyBriefing/pull/6))   |
| 5   | Domain model (Category, Topic, Profile) with validation, no file IO | B1 AC1       | Done ([#7](https://github.com/davidbrownell/DailyBriefing/pull/7))   |
| 6   | Decision record: state store and locking                            | A1           | Done ([#8](https://github.com/davidbrownell/DailyBriefing/pull/8))   |
| 7   | Local state store with cross-process locking                        | N6, M1 AC3   | Done ([#8](https://github.com/davidbrownell/DailyBriefing/pull/8))   |
| 8   | Decision record: profile file format                                | A1           | Done ([#9](https://github.com/davidbrownell/DailyBriefing/pull/9))   |
| 9   | Profile loading: clear errors, fallback to last valid profile       | B2           | Done ([#9](https://github.com/davidbrownell/DailyBriefing/pull/9))   |
| 10  | Item model and reading-time estimate with configurable speed        | F2 AC3       | Done ([#10](https://github.com/davidbrownell/DailyBriefing/pull/10)) |
| 11  | Decision record: plug-in discovery                                  | A1           | Done ([#11](https://github.com/davidbrownell/DailyBriefing/pull/11)) |
| 12  | Plug-in contracts with availability check; registry; `plugins list` | N1, N2       | Done ([#11](https://github.com/davidbrownell/DailyBriefing/pull/11)) |
| 13  | Fixture finder reading candidates from a local file                 | N4           | Done ([#12](https://github.com/davidbrownell/DailyBriefing/pull/12)) |
| 14  | Fixed stand-in scorer                                               | N4 AC1       |                                                                      |
| 15  | Naive selection: highest-scoring items up to the daily limit        | F2 AC1       |                                                                      |
| 16  | Minimal HTML renderer: contents, reading times, item metadata       | H1, H2       |                                                                      |
| 17  | Synced-folder delivery target                                       | I1           |                                                                      |
| 18  | `build` command connecting the stages; first end-to-end digest      | L4 (partial) |                                                                      |

## Phase 2: Curation depth

Pure logic, except the `explain` command; tests derive from the end-to-end scenarios in the requirements (§6).

| #   | Pull request                                                  | Stories        | Status |
| --- | ------------------------------------------------------------- | -------------- | ------ |
| 19  | Per-category allotments and leftover redistribution           | F3, scenario 6 |        |
| 20  | Fixed topics, including overflow of allotment and daily limit | B3, scenario 8 |        |
| 21  | Score threshold; no filler                                    | F4, scenario 7 |        |
| 22  | Rule-based scorer plug-in                                     | F1 AC1         |        |
| 23  | Selection explanations and `explain` command                  | F5             |        |

## Phase 3: State and feedback

Decision records are added where a component is chosen.

| #   | Pull request                               | Stories | Status |
| --- | ------------------------------------------ | ------- | ------ |
| 24  | Seen items; no repeats across digests      | E1 AC2  |        |
| 25  | Domain status: on trial, approved, blocked | D1, D2  |        |
| 26  | Action-mark IDs and printed-action codec   | J3      |        |
| 27  | Email action-mark codec                    | J4      |        |
| 28  | Append-only event log                      | K7      |        |
| 29  | Event fingerprints; apply once             | K5      |        |
| 30  | Conflict resolution                        | K6      |        |
| 31  | Email collector                            | K2      |        |
| 32  | `sync` command                             | K1      |        |

## Phase 4: Real-world plug-ins

The requirements' open questions (§9) need answers before this phase, not earlier.

| #   | Pull request           | Stories                  | Status |
| --- | ---------------------- | ------------------------ | ------ |
| 33  | News-search finder     | C1 AC1, C2 AC1 (partial) |        |
| 34  | Text extraction        | E2                       |        |
| 35  | Near-duplicate merging | E1 AC1                   |        |
| 36  | E-book renderer        | H3 AC1 (partial)         |        |
| 37  | Email delivery         | I1 AC2 (partial)         |        |
| 38  | Scheduling             | L1                       |        |

## Not yet scheduled

Must-have stories or acceptance criteria not covered by any phase above:

- C2 AC1: web-search, community-ranked, and fixed-content finders
- D4: change summary with undo
- F1 AC2: AI-based scorer and AI provider plug-in
- F2 AC2: reading-time tolerance
- G1: core categories and home-location default topics
- H3: responsive web format, device-class adaptation, several formats per build
- I2: delivery retry and pending deliveries
- J1, J2 AC2: action marks in every renderer; mark expiry
- K2: annotation collector
- L6, M1 AC2: run logs with redaction
- M2: credentials store
- M3: fetcher enforcing site rules
