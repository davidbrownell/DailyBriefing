# Personal Daily Reading Curator — Requirements (User Stories)

Version 0.4 · Approved · 2026-12-05

## 1. Purpose

The Curator finds and selects content that fits the reader's interests and packages it once a day for reading offline. The reader keeps a list of topics, not a list of sources, and adjusts the selection through feedback given while reading, including when offline.

## 2. Roles

| Role | Description |
|---|---|
| **Reader** | Reads the daily digest and gives feedback. The main beneficiary. |
| **Operator** | Installs, configures, and runs the system on a host. Often the same person as the reader. |
| **Developer** | Builds and maintains the core. |
| **Plug-in author** | Adds support for new content sources, feedback methods, output formats, delivery methods, scoring methods, AI providers, text extraction methods, or notification channels. |

## 3. Definitions

| Term | Meaning |
|---|---|
| **Category** | A grouping of topics (e.g. *News*, *Local Sports*) with a reading-minute allotment. Each category provides default topics, used when the reader defines no topics in that category. |
| **Topic** | A specific interest within a category (e.g. *local Atlanta news* in News; *Seahawks* and *Mariners* in Local Sports). Topics have no reading-time limit; their items count against their category's allotment. |
| **Home location** | The reader's location. Local categories derive their default topics from it; topics the reader defines may name any location. |
| **Interest profile** | Home location, categories, reading minutes allotted to each category, their topics, topic weights, the total daily limit, and the approved and blocked domain lists. |
| **Digest** | One day's output: a selected, ordered set of items within the daily limit. Each digest has a unique ID. |
| **Domain status** | *approved*, *on trial*, or *blocked*. |
| **Action mark** | A way to act on an item that is built into the digest: printed text the reader can highlight, an email link, or a web link. |
| **Plug-in types** | *Finder* finds content. *Collector* collects feedback. *Renderer* produces an output format. *Delivery target* moves output to a device. *Scorer* scores items. *AI provider* gives access to an AI model. *Text extractor* extracts clean full text. *Notifier* sends notifications through a channel. |
| **Build / Sync** | Build = full daily run. Sync = collect and apply feedback only. |

## 4. Priorities

**M** = must · **S** = should · **C** = could

Each story lists acceptance criteria (AC).

---

## 5. Epics and stories

### Epic A — Development constraints

**US-A1 · Reuse existing components (M)**
As a developer, I want to use existing open-source components wherever they meet a need, so that I don't spend time rebuilding solved problems.
- AC1: Every major component has a recorded decision: reused (which component) or built (what gap it fills).
- AC2: Custom code is limited to gaps no suitable component covers.

**US-A2 · No ties to a technology (M)**
As a developer, I want the design to be independent of any specific language, framework, storage engine, or AI provider, so that implementation choices can change without rewriting the requirements.
- AC1: No requirement names a specific technology except as an example.
- AC2: The AI provider can be replaced without core changes.

**US-A3 · No ties to a reader (M)**
As a developer, I want the core to contain no logic for a specific reading device or app, so that the system works with any reader through plug-ins.
- AC1: All device- or app-specific code lives in plug-ins.
- AC2: Removing every device-specific plug-in leaves a core that still builds, runs, and passes its tests.

---

### Epic B — Interest profile

**US-B1 · Define interests as topics (M)**
As a reader, I want to describe my interests as topics (e.g. local Atlanta news, Seahawks, Mariners), so that I never have to maintain a list of feeds or sources.
- AC1: A topic belongs to one category and has a name, a weight, and optional search terms.
- AC2: A digest can be produced from topics alone, with an empty domain list.

**US-B2 · Edit the profile easily (M)**
As a reader, I want my profile to be a human-readable file I can edit, so that I can change my interests without special tools.
- AC1: Changes to the profile take effect at the next build.
- AC2: An invalid profile is rejected with a clear message, and the last valid profile is used instead.

**US-B3 · Content that always appears (M)**
As a reader, I want some topics (e.g. the local weather forecast) to appear in every digest, so that my daily essentials are never pushed out.
- AC1: Topics marked *fixed* appear in every digest regardless of score.
- AC2: Fixed topics are included even when doing so exceeds their category's allotment or the daily limit.

**US-B4 · Automatic adjustment (S)**
As a reader, I want topic weights to adjust automatically from my feedback, so that the digest keeps up with my changing interests without manual tuning.
- AC1: Weight changes stay within limits I configure.
- AC2: Each automatic change is recorded and can be reviewed.

**US-B5 · Undo profile changes (S)**
As a reader, I want to see the history of my profile and roll it back, so that I can recover from a bad change.
- AC1: Any earlier version can be restored with one command.

---

### Epic C — Content discovery

**US-C1 · Find content by topic (M)**
As a reader, I want the system to find candidate items for each topic on its own, so that I get fresh content without curating sources.
- AC1: Each enabled topic produces candidates from at least one finder.
- AC2: Discovery is limited to a configurable time window per topic (e.g. 24–48 hours for news).

**US-C2 · Several kinds of discovery (M)**
As a reader, I want content from news search, general web search, community-ranked sources, and fixed-content providers, so that the digest covers both news and interesting longer reads.
- AC1: At least one finder of each kind is available.
- AC2: Every finder that is enabled and reachable runs on each build.

**US-C3 · Feeds used automatically (S)**
As a reader, I want the system to find and use feeds from approved domains without showing them to me, so that I get reliable sourcing without maintaining feeds.
- AC1: When an approved domain publishes a feed, it is detected and used with no input from the reader.

---

### Epic D — Domain approval

**US-D1 · Mark new sources (M)**
As a reader, I want items from domains I haven't seen before to be marked as new, so that I know when I'm reading an unfamiliar source.
- AC1: Domains not seen before start *on trial*.
- AC2: Items from on-trial domains are visibly marked and carry approve and block action marks.

**US-D2 · Approve or block a domain (M)**
As a reader, I want to approve or block a domain from inside the digest, so that I control which sources appear.
- AC1: Blocked domains never appear in later digests.
- AC2: Approved domains are favored in selection.
- AC3: Explicit actions always override automatic rules.

**US-D3 · Decisions made for me when I do nothing (S)**
As a reader, I want on-trial domains to be approved or dropped automatically based on how I engage with them, so that sources are curated even when I give no explicit feedback.
- AC1: After a configurable amount of positive engagement (e.g. articles read fully), a domain is approved.
- AC2: After a configurable amount of negative engagement (e.g. skipped N times), it is dropped.

**US-D4 · See and undo changes (M)**
As a reader, I want each digest to show changes applied since the previous one, with an undo for each, so that I can correct mistakes.
- AC1: The summary lists every domain status change since the last digest.
- AC2: Each change has an undo action mark.

**US-D5 · Suggested sources (C)**
As a reader, I want occasional suggestions for new domains or topics, so that my reading doesn't become narrow.
- AC1: Suggestions appear in the digest as optional approvals and never change status on their own.

---

### Epic E — Processing

**US-E1 · No duplicates (M)**
As a reader, I want each story only once, even when many outlets publish it, so that I don't waste reading time.
- AC1: Near-duplicate items (e.g. syndicated wire stories) are merged into one.
- AC2: An item that appeared in an earlier digest never appears again.

**US-E2 · Clean, full text (M)**
As a reader, I want the full article text without ads or page clutter, so that I can read comfortably offline.
- AC1: Every included item contains its full readable text, or is clearly marked as a summary with a link when full text isn't available (configurable).
- AC2: Images that matter to an item are kept when the output format supports them.

---

### Epic F — Curation and reading limit

**US-F1 · Relevant selection (M)**
As a reader, I want items ranked by how well they match my interests, so that the digest contains what I care about most.
- AC1: Scoring takes into account topic weight, domain status, freshness, and past feedback.
- AC2: Both rule-based and AI-based scoring are supported, chosen by configuration.

**US-F2 · Bounded daily reading time (M)**
As a reader, I want to optionally set a maximum daily reading time, so that I can finish the digest without feeling overwhelmed.
- AC1: The daily limit is an optional setting; when not set, it defaults to 60 minutes.
- AC2: Estimated total reading time doesn't exceed the daily limit by more than a configurable tolerance (default 5%), except as required by fixed topics (US-B3).
- AC3: Reading speed for estimates is configurable.

**US-F3 · Balance across categories (M)**
As a reader, I want each category to get its share of the limit, so that one busy news day doesn't push out my other interests.
- AC1: Within each category's allotment, fixed topics are selected first, then other items; leftover time goes to the highest-scoring remaining items.

**US-F4 · Quality over filler (M)**
As a reader, I want a shorter digest rather than one padded with weak items, so that my time is well spent.
- AC1: Items below a configurable score threshold are never included to fill time, even when a category ends up below its allotment.

**US-F5 · Explain a selection (S)**
As a reader, I want to ask why an item was included, so that I can trust and tune the curation.
- AC1: Each selected item's score, topic, and contributing factors are recorded and can be queried.

---

### Epic G — Content categories

**US-G1 · Core categories (M)**
As a reader, I want the News, Local Sports, Local Weather, and Technology Trends categories supported, so that my main interests are covered from the start.
- AC1: Each category produces content from its default topics when the reader defines no topics in it.
- AC2: When the reader defines topics in a category, items from those topics are selected first; general category content that meets the score threshold (US-F4) fills any remaining time in the category's allotment.
- AC3: Default topics for Local Sports and Local Weather are derived from the home location.

**US-G2 · Social posts (S)**
As a reader, I want interesting posts from social platforms included where possible, so that I see notable discussion without browsing feeds.
- AC1: Social content is collected only through automated methods allowed by each platform's terms (e.g. official APIs, the platform's own feeds or email digests).
- AC2: No content that requires logging in to an account is scraped.

**US-G3 · Family information (C)**
As a reader, I want news about my family included from sources I explicitly configure, so that I stay informed while my privacy is protected.
- AC1: Family content comes only from sources the reader sets up (e.g. alerts on names, shared calendars or albums).
- AC2: Family names never appear in plain text outside the digest content (see US-M1).

---

### Epic H — Organization and output

**US-H1 · Organized digest (M)**
As a reader, I want the digest grouped by topic, with a table of contents and reading times, so that I can choose what to read and when.
- AC1: Each section and item shows its estimated reading time.
- AC2: Each item shows title, source domain, author (if known), date, and a link to the original.

**US-H2 · Works offline (M)**
As a reader, I want the digest fully readable with no connection, so that I can read anywhere.
- AC1: Opening and reading the output needs no network access.

**US-H3 · Fits my device (M)**
As a reader, I want output suited to the device I'm using (phone, tablet, e-ink, desktop), so that reading is comfortable on each.
- AC1: At least one reflowable e-book format and one responsive web format are available.
- AC2: Output adapts to the device class (e.g. image size and color depth for e-ink, touch-target size for touch devices).
- AC3: One build can produce several formats.

**US-H4 · Accessible output (S)**
As a reader, I want semantic headings, alt text, and adjustable text size where the format allows, so that the digest stays readable in every situation.

**US-H5 · Archive (S)**
As a reader, I want past digests kept and searchable, so that I can find something I read earlier.
- AC1: Digests are kept for a configurable period (default 1 year).

---

### Epic I — Delivery

**US-I1 · Delivered automatically (M)**
As a reader, I want the digest to arrive on my devices without any action from me, so that it's ready when I want to read.
- AC1: Delivery targets are chosen by configuration.
- AC2: At least these kinds of targets are supported: email to a device, a synced folder, and a locally attached device (S).

**US-I2 · Delivery failures handled (M)**
As an operator, I want unreachable delivery targets skipped and retried, so that one offline device doesn't break the run.
- AC1: Each target checks at run time whether it is reachable.
- AC2: Targets that can't be reached are reported and retried at the next run or sync.

---

### Epic J — Feedback while offline

**US-J1 · Act from inside the digest (M)**
As a reader, I want to approve, block, rate, or undo directly from the digest, so that I can give feedback while I read.
- AC1: Every output format includes every form of action mark it can carry: printed text to highlight, email links, web links.

**US-J2 · Feedback offline (M)**
As a reader, I want feedback given offline to be kept and applied later, so that my actions aren't lost when I have no connection.
- AC1: Feedback from an offline device is applied at the next sync after the device or its data becomes reachable.
- AC2: Action marks stay valid for a configurable period (default 30 days), so feedback on older digests is still applied.

**US-J3 · Clear printed actions (M)**
As a reader, I want printed actions to work by highlighting them, so that I can give feedback on readers that don't support links.
- AC1: Each printed action contains the action, the domain or item, and a short ID (e.g. `BLOCK example.com #a17`).
- AC2: A highlight of the whole line is enough to apply the action, with no surrounding context.

**US-J4 · Email actions with no typing (M)**
As a reader, I want email-link actions to need nothing more than tapping send, so that feedback takes one step.
- AC1: The generated message is fully readable by machine without anything typed by the reader.

**US-J5 · Reading behavior counts (S)**
As a reader, I want my reading behavior (progress, ordinary highlights) to count as feedback, so that the system learns even when I take no explicit action.
- AC1: Where a source provides them, reading progress and highlights are recorded as implicit signals.
- AC2: Ordinary highlights raise interest in the item's topic (C).

---

### Epic K — Collecting feedback from any reader

**US-K1 · Collection method chosen at sync time (M)**
As a reader, I want the system to collect feedback from whatever methods are available when it syncs, so that I can switch devices or reading apps freely.
- AC1: At each sync, every enabled collector checks whether its source is reachable (e.g. device attached, mailbox reachable, synced folder present).
- AC2: Every reachable collector runs. Unreachable ones are skipped and reported.

**US-K2 · Initial collectors (M)**
As a reader, I want email actions and at least one reader-annotation method supported from the start, so that feedback works on day one.
- AC1: An email collector and one annotation collector are provided.

**US-K3 · Only new feedback (M)**
As an operator, I want each collector to retrieve only feedback it hasn't seen before, so that syncs are fast and nothing is processed twice.
- AC1: Each collector keeps its own position marker across syncs.

**US-K4 · One failure doesn't stop the rest (M)**
As an operator, I want a failing collector skipped and logged, so that one broken method doesn't block feedback from the others or the build.

**US-K5 · Feedback applied once (M)**
As a reader, I want an action I took to count once, even if it arrives by more than one route, so that my lists reflect what I intended.
- AC1: Events with the same fingerprint are applied once.
- AC2: Applying an event repeatedly has the same effect as applying it once.

**US-K6 · Conflicts resolved predictably (M)**
As a reader, I want my most recent decision to win when actions conflict, so that the outcome matches my latest intent.
- AC1: Among conflicting explicit events, the one with the latest time wins. Events without a time use the time they were collected and lose to events that have one.
- AC2: Explicit actions always override implicit signals.

**US-K7 · Record of feedback (M)**
As a reader, I want every feedback event kept in a log, so that I can see what was applied and why.
- AC1: Events are stored in an append-only log.
- AC2: Malformed or unrecognized events are logged and ignored.

---

### Epic L — Operation

**US-L1 · Runs every day on its own (M)**
As a reader, I want a new digest every day without doing anything, so that fresh content is always waiting.
- AC1: A build runs at a configured time with no one present.
- AC2: A missed build (e.g. host was off) runs at the next opportunity, at most once (S).

**US-L2 · Sync separately from builds (S)**
As a reader, I want feedback synced whenever a device becomes available, not only at build time, so that my changes take effect sooner.
- AC1: Sync can be triggered on demand or by an event (e.g. device attach), separately from builds.

**US-L3 · One-off builds (S)**
As a reader, I want to run a build with temporary overrides (e.g. a 90-minute limit, only some topics), so that I can adjust a single day without changing my profile.
- AC1: Overrides don't change the stored profile.

**US-L4 · Dry run (S)**
As an operator, I want to preview a build without delivering it or changing state, so that I can test configuration changes safely.

**US-L5 · Know when something's wrong (S)**
As a reader, I want to be told when a build fails entirely or nothing could be delivered, so that I'm not left without a digest unknowingly.
- AC1: A notification is sent through a configured channel.

**US-L6 · Run logs (M)**
As an operator, I want each run to log items found, dropped (with reasons), selected, total reading time, plug-in availability, and errors, so that I can find and fix problems.

**US-L7 · Report on feedback sources (S)**
As a reader, I want each digest to state which feedback methods reported in and which weren't reachable, so that I know my actions were received.

---

### Epic M — Privacy, security, and compliance

**US-M1 · Private profile (M)**
As a reader, I want my profile, especially family names, kept private, so that personal information doesn't leak to third parties.
- AC1: Profile data is sent to external services only as needed for the requested function.
- AC2: Profile data never appears in plain text in action marks, delivery metadata, or logs.
- AC3: All state is stored locally under the reader's control by default.

**US-M2 · Protected credentials (M)**
As an operator, I want credentials stored separately from configuration and never logged or included in output, so that accounts stay secure.

**US-M3 · Respect site rules (M)**
As an operator, I want the system to respect site terms, robots directives, rate limits, paywalls, and login requirements, so that its use is lawful and doesn't get accounts or networks blocked.

**US-M4 · Controlled costs (S)**
As an operator, I want recurring service costs kept under a monthly limit I set (initial target USD 20), so that running the tool stays affordable.
- AC1: Spending is tracked and reported where providers expose it.
- AC2: When the limit is close, the system switches to cheaper modes (e.g. rule-based scoring) instead of exceeding it.

---

### Epic N — Extensibility and maintenance

**US-N1 · Add plug-ins without core changes (M)**
As a plug-in author, I want documented contracts for every plug-in type, so that I can add support for new sources, devices, and services without changing the core.
- AC1: A new plug-in can be added and used with no core code changes.
- AC2: Each plug-in provides an availability check and declares its configuration and credential needs.

**US-N2 · See installed plug-ins (S)**
As an operator, I want to list installed plug-ins and whether each is available, so that I can confirm the setup.

**US-N3 · Stable contracts (S)**
As a plug-in author, I want plug-in contracts versioned, with migration notes for breaking changes, so that my plug-ins keep working across releases.

**US-N4 · Tests without network access (M)**
As a developer, I want the core logic (rule-based scoring, selection, merging, conflict handling, state changes) testable without network access, so that changes can be checked reliably.
- AC1: AI-based scoring can be replaced by a fixed test stand-in.

**US-N5 · Backup and migration (S)**
As an operator, I want to export and import all state in a documented format, so that I can back up or move the system to another host.

**US-N6 · Safe concurrent runs (M)**
As an operator, I want two runs or syncs happening at once to never corrupt state, so that scheduled and manual operations can overlap safely.

**US-N7 · Runs on common hosts (S)**
As an operator, I want the system to run on major desktop operating systems, an always-on home server, or a small cloud host, so that I can choose where it runs.

---

### Epic O — Management

**US-O1 · Scriptable control (M)**
As an operator, I want every operation and query available through a command-line or equivalent scriptable interface, so that the system can be automated and inspected.
- AC1: The interface covers: profile view and edit, domain status view and change, explanations, event log, plug-in list, build, and sync.

**US-O2 · Conversational management (C)**
As a reader, I want to manage the system by talking to an AI assistant (e.g. "less politics, more long-form tech"), so that tuning feels natural.
- AC1: An assistant front end can be layered on the scriptable interface without core changes.

**US-O3 · Settings page (C)**
As a reader, I want a simple web page for changes made while online, so that I can correct lists without editing files.

**US-O4 · Configurable defaults (M)**
As an operator, I want every threshold, limit, and default in this document configurable without code changes, so that the system can be tuned to my habits.

---

## 6. Example end-to-end acceptance scenarios

1. **Day one:** Given five topics, an empty domain list, enough qualifying content to fill every category, and fixed topics that fit within their categories' allotments, when the scheduled build runs, then a digest of 57–63 minutes containing every fixed topic is delivered with no input from the reader.
2. **Blocking while offline:** Given an offline e-reader, when the reader highlights `BLOCK example.com #a17` and the device later becomes reachable, then after the next sync example.com is blocked, the next digest contains nothing from it, and the change is listed with an undo action.
3. **Same action by two routes:** Given the same approve action sent by email and by highlight, when both are collected, then the change log shows one entry.
4. **No collectors reachable:** Given every collector is unreachable, when a build runs, then a digest is still produced and delivered, and the unreachable collectors are reported.
5. **New device:** Given a new collector plug-in, when it is installed, then it is used at the next sync with no core code change.
6. **Heavy news day:** Given three hours of qualifying news, when a build runs, then the digest stays within the daily limit and every category's allotment is respected.
7. **Slow news day:** Given too little content above the score threshold to fill a category, when a build runs, then the category ends below its allotment and no below-threshold items are included.
8. **Oversized fixed topic:** Given fixed topics whose items exceed their category's allotment, when a build runs, then every fixed topic is included, even if this exceeds the category's allotment or the daily limit.

## 7. Out of scope

- Scraping social platforms or other services that require logging in.
- Collecting friends' or family members' personal posts from closed platforms.
- Getting around paywalls.
- A custom reading app. Reading happens in existing apps and devices.
- Sharing between several users or social features.
- Real-time or breaking-news alerts.

## 8. Assumptions

- An always-on host is available for scheduled builds.
- At least one internet search or news service is available within the cost limit.
- The reader uses at least one feedback method that a collector supports.

## 9. Open questions

1. Which social platforms, if any, justify paid API access?
2. Which sources count as "family information," and what privacy limits apply?
3. Should the daily limit flex by weekday?
4. How much automatic weight adjustment is acceptable before the reader confirms?
5. Should a digest skip days, or merge leftover content, when recent digests haven't been opened?
