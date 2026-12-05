---
type: Change
title: Add architecture, roadmap, and decision-record template
description: Adds docs/ARCHITECTURE.md, docs/ROADMAP.md, and the docs/decisions record template; approves the requirements as v0.4.
tags: [architecture, roadmap, decision-records, requirements, documentation]
status: approved
generated: { by: "claude-code/claude-opus-5-5", at: "2026-12-05T12:05:36" }
---
# Summary

Adds the architecture and the implementation roadmap for the Personal Daily Reading Curator, a template for decision records, and moves the requirements from v0.3 (draft) to v0.4 (approved).

# Contents

- **`docs/ARCHITECTURE.md`**:
  - Principles: the core knows no devices, sources, or providers; core logic is pure; one failure never stops a run; state is local; every number is configuration.
  - Dependency rule: the core and plug-ins depend only on plug-in contracts; plug-ins are discovered at run time.
  - Eight plug-in types (finder, renderer, delivery target, collector, scorer, AI provider, text extractor, notifier). Each contract has an availability check, a configuration and credential declaration, and a contract version.
  - Build and sync flows, with each stage mapped to its owner and stories. Action marks are encoded and decoded only by the core.
  - Shared services (configuration, credentials, fetcher, cost guard, logging, clock), the state inventory and its write rules, the CLI as the single entry point, and the decision records expected early.
- **`docs/ROADMAP.md`**: pull request rules (one concern per PR, about 400 lines, story traceability, decision records just in time, `main` always works) and 38 pull requests in five phases: architecture, an offline walking skeleton, curation depth, state and feedback, and real-world plug-ins. It also lists the must-have stories that are not yet scheduled.
- **`docs/decisions/`**: a README with numbering, one-decision-per-record, and supersede conventions, and `0000-template.md` (context, options with reuse-or-build fit and gaps, decision, consequences).
- **`docs/REQUIREMENTS.md`**: v0.4, approved. The plug-in author role, the plug-in type definitions, and US-N1 now cover all eight plug-in types, matching the architecture.

# Rationale

The requirements fix scope but leave structure open. The architecture defines component boundaries and the core/plug-in split before any code, so later pull requests can each change one stage without changing the core (US-A2, US-A3, US-N1). The roadmap orders the work as a walking skeleton followed by small, traceable pull requests, so the system works after each merge. Decision records satisfy US-A1 by recording each reuse-or-build choice next to the code that depends on it. Defining the architecture showed that scorers, AI providers, text extractors, and notifiers are also interchangeable plug-ins, so the requirements were updated to include them and then approved.
