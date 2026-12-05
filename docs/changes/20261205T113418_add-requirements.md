---
type: Change
title: Add requirements for the Personal Daily Reading Curator
description: Adds docs/REQUIREMENTS.md, the user-story requirements (v0.3 draft) for the daily reading curator.
tags: [requirements, user-stories, documentation]
status: draft
generated: { by: "claude-code/claude-opus-5-5", at: "2026-12-05T11:34:18" }
---
# Summary

Adds `docs/REQUIREMENTS.md`, version 0.3 (draft) of the requirements for the Personal Daily Reading Curator. The curator finds content that matches the reader's topics and packages it once a day as a digest that can be read offline. The reader adjusts the selection with feedback given from inside the digest, including while offline.

# Contents

- **Roles and definitions**: reader, operator, developer, and plug-in author; terms such as category, topic, interest profile, digest, domain status, action mark, and the four plug-in types (finder, collector, renderer, delivery target).
- **Priorities**: each story is marked must, should, or could, and has acceptance criteria.
- **Epics A–O**:
  - A: development constraints (reuse components, no ties to a technology or reader).
  - B: interest profile.
  - C: content discovery.
  - D: domain approval.
  - E: processing (deduplication, full text).
  - F: curation and the daily reading limit.
  - G: content categories.
  - H: organization and output.
  - I: delivery.
  - J: feedback while offline.
  - K: collecting feedback from any reader.
  - L: operation.
  - M: privacy, security, and compliance.
  - N: extensibility and maintenance.
  - O: management.
- **End-to-end scenarios**: eight acceptance scenarios, including blocking a domain offline, receiving the same action by two routes, heavy and slow news days, and an oversized fixed topic.
- **Scope**: out-of-scope items, assumptions, and five open questions.

# Rationale

The repository has no implementation yet. Writing the requirements first fixes the scope, priorities, and acceptance criteria before any design or code work. The stories avoid naming specific technologies, readers, or AI providers so that implementation choices stay open (US-A2, US-A3).
