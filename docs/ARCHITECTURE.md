# Architecture

Status: Approved · Requirements baseline: [REQUIREMENTS.md](REQUIREMENTS.md) v0.4

This document defines the system's components, the boundary between the core and plug-ins, and the flow of data through a build and a sync. Story IDs (e.g. US-F3) refer to the requirements. Choices of specific libraries or services are recorded separately as [decision records](decisions/README.md) (US-A1).

## 1. Principles

| Principle                                               | Consequence                                                                                                                                | Stories    |
| ------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ | ---------- |
| The core knows no devices, apps, sources, or providers. | Everything that talks to the outside world, or that has more than one interchangeable implementation, is a plug-in.                        | A2, A3, N1 |
| Core logic is pure where possible.                      | Scoring, selection, merging, conflict resolution, and state transitions take data in and return data out, with no network or clock access. | N4         |
| One failure never stops a run.                          | Every plug-in call is isolated; failures are logged, reported, and skipped.                                                                | C2, I2, K4 |
| State is local and owned by the reader.                 | All state lives in one local store under a single data directory.                                                                          | M1         |
| Every number is configuration.                          | Thresholds, limits, and defaults are read from configuration with documented defaults.                                                     | O4         |

## 2. Context

```mermaid
flowchart LR
    Reader -- edits --> Profile[(Profile file)]
    Operator -- CLI --> System
    Profile --> System[Curator]
    Sources[Content sources] -- finders --> System
    System -- renderers + delivery targets --> Devices[Reading devices / apps]
    Devices -- action marks, highlights, progress --> Collectors[Feedback sources]
    Collectors -- collectors --> System
    System <--> State[(Local state)]
```

## 3. Core and plug-ins

### 3.1 Dependency rule

```mermaid
flowchart TD
    CLI[Interface: CLI] --> Core
    Core --> Contracts[Plug-in contracts]
    Plugins[Plug-ins] --> Contracts
```

- The core depends only on the contracts, never on a plug-in.
- Plug-ins depend only on the contracts and the shared services the core exposes through them (§5).
- Plug-ins are discovered at run time; adding one requires no core change (US-N1 AC1). With every device-specific plug-in removed, the core still builds and its tests still pass (US-A3 AC2).

### 3.2 Plug-in types

| Type                | Responsibility                                                                                                                 | Used per run                    | Stories                |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------ | ------------------------------- | ---------------------- |
| **Finder**          | Returns candidate items for a topic within a time window.                                                                      | Every enabled and available one | C1, C2, C3, G1, G2, G3 |
| **Renderer**        | Produces one output format from a selected digest, handling each item's media type and every action mark the format can carry. | Every configured one            | H1–H4, J1              |
| **Delivery target** | Moves rendered output to a device or location.                                                                                 | Every configured one            | I1, I2                 |
| **Collector**       | Retrieves feedback events not seen before from one source.                                                                     | Every enabled and available one | J2, J5, K1–K4          |
| **Scorer**          | Scores candidates. Rule-based and AI-based implementations; a fixed stand-in for tests.                                        | One, chosen by configuration    | F1, M4 AC2, N4         |
| **AI provider**     | Model access for plug-ins and front ends that need it, such as the AI-based scorer.                                            | One, chosen by configuration    | A2 AC2, O2             |
| **Text extractor**  | Turns a fetched page into clean content in its original media type, with relevant images and an estimated reading time.        | One, chosen by configuration    | E2, F2 AC3             |
| **Notifier**        | Reports a failed build or failed delivery.                                                                                     | Every configured one            | L5                     |

Every plug-in contract includes:

- An **availability check**, run before each use (US-N1 AC2, US-I2 AC1, US-K1 AC1).
- A **declaration** of its configuration settings and credential needs (US-N1 AC2).
- A **contract version**; breaking changes come with migration notes (US-N3).

Items keep their content in its original format, labeled with a media type, so new formats need no core change.

A plug-in that needs another plug-in type (e.g. the AI-based scorer needs an AI provider) receives it from the core through its contract, never by importing it, so either can be replaced on its own.

## 4. Flows

### 4.1 Build

A build always begins with a sync, so the newest feedback shapes the digest. A build succeeds even when no collector is reachable (scenario 4).

```mermaid
flowchart TD
    A[Load profile + run overrides] --> B[Sync feedback - §4.2]
    B --> C[Find candidates per topic]
    C --> D[Filter: blocked domains, seen items, site rules]
    D --> E[Extract content]
    E --> F[Merge near-duplicates]
    F --> G[Score]
    G --> H[Select within allotments and limit]
    H --> I[Render each format]
    I --> J[Deliver to each reachable target]
    J --> K[Record: archive, seen items, explanations, run log]
```

| Stage        | Owner            | Stories                           |
| ------------ | ---------------- | --------------------------------- |
| Load profile | Core             | B1, B2, L3                        |
| Find         | Finders          | C1–C3, G1–G3                      |
| Filter       | Core             | D2 AC1, E1 AC2, M3                |
| Extract      | Text extractor   | E2                                |
| Merge        | Core             | E1 AC1                            |
| Score        | Scorer           | F1, B4                            |
| Select       | Core             | B3, F2, F3, F4, G1 AC2            |
| Render       | Renderers        | D1 AC2, D4, H1–H4, J1, J3, J4, L7 |
| Deliver      | Delivery targets | I1, I2                            |
| Record       | Core             | F5, H5, L6                        |

A dry run (US-L4) executes every stage through Render and writes nothing to state or targets.

### 4.2 Sync

```mermaid
flowchart TD
    A[Check availability of each collector] --> B[Collect new events from each reachable collector]
    B --> C[Decode and validate events]
    C --> D[Drop events already applied - fingerprint]
    D --> E[Resolve conflicts]
    E --> F[Apply to state]
    F --> G[Append to event log and change log]
    G --> H[Retry undelivered digests]
```

| Stage             | Owner                    | Stories        |
| ----------------- | ------------------------ | -------------- |
| Collect           | Collectors               | K1–K4          |
| Decode            | Core (action-mark codec) | J3, J4, K7 AC2 |
| De-duplicate      | Core                     | K5             |
| Resolve conflicts | Core                     | K6             |
| Apply             | Core                     | B4, D2, D3, J5 |
| Log               | Core                     | D4, K7         |
| Retry delivery    | Delivery targets         | I2 AC2         |

### 4.3 Action marks

Action marks are encoded and decoded by the core, not by renderers or collectors. Every renderer emits marks through the same encoder and every collector hands raw content to the same decoder, so a mark written in one format can be read back through any collector (scenario 3). A mark carries an action, a target, and a short ID; it never carries profile data in plain text (US-M1 AC2).

## 5. Shared services

The core provides these to all stages and plug-ins so that each concern is handled once.

| Service           | Purpose                                                                                | Stories        |
| ----------------- | -------------------------------------------------------------------------------------- | -------------- |
| **Configuration** | Typed settings with documented defaults; per-plug-in sections.                         | O4, N1 AC2     |
| **Credentials**   | Read from a store separate from configuration; never logged or rendered.               | M2             |
| **Fetcher**       | Outbound HTTP that enforces robots directives, rate limits, and login/paywall refusal. | M3             |
| **Cost guard**    | Tracks spending and switches to cheaper modes near the monthly limit.                  | M4             |
| **Logging**       | Structured run logs with redaction of profile data and credentials.                    | L6, M1 AC2, M2 |
| **Clock**         | Injected time source, so time-dependent logic is testable.                             | N4             |

## 6. State

| Data                             | Store                                    | Stories |
| -------------------------------- | ---------------------------------------- | ------- |
| Profile                          | Reader-edited file, with version history | B2, B5  |
| Last valid profile               | State store                              | B2 AC2  |
| Domain status and change log     | State store                              | D1–D4   |
| Topic weight history             | State store                              | B4      |
| Seen items                       | State store                              | E1 AC2  |
| Feedback event log (append-only) | State store                              | K5, K7  |
| Collector position markers       | State store                              | K3      |
| Selection explanations           | State store                              | F5      |
| Digest archive                   | State store + rendered files             | H5      |
| Pending deliveries               | State store                              | I2      |
| Spending                         | State store                              | M4      |

Rules:

- All writes go through the core; plug-ins receive and return data but never write state directly.
- Writes are transactional and serialized across processes, so overlapping builds and syncs cannot corrupt state (US-N6).
- All state is exportable to and importable from a documented format (US-N5).

## 7. Interfaces

The command-line interface is the single entry point for every operation and query (US-O1). Other front ends, such as a conversational assistant (US-O2) or a settings page (US-O3), are layered on it and add no core logic. Scheduling (US-L1) is external to the core: a scheduler invokes `build` and `sync`.

## 8. Decision records

Each reuse-or-build choice (US-A1 AC1) is recorded in [docs/decisions](decisions/README.md) no later than the pull request containing the first code that depends on it. Decisions expected early:

| Decision                        | Needed by                            |
| ------------------------------- | ------------------------------------ |
| Profile file format             | Profile loading                      |
| Plug-in discovery mechanism     | Plug-in registry                     |
| CLI framework                   | First CLI command                    |
| Settings file formats           | Configuration service                |
| State store and locking         | Profile loading (last valid profile) |
| Text extraction component       | Extract stage                        |
| Near-duplicate detection method | Merge stage                          |
| E-book generation component     | First e-book renderer                |
