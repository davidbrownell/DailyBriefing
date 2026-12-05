---
type: Change
title: Add minimal HTML renderer
description: Adds the digest model, the renderer hook specification, and an html_renderer plug-in that writes one self-contained HTML file.
tags: [rendering, html, plugins, digest]
status: approved
generated: { by: "claude-code/claude-opus-5-5", at: "2026-12-05T17:24:01" }
---
# Summary

Covers roadmap PR 16 (US-H1, US-H2): a `Digest` of topic `Section`s, a `RendererSpec` hook for renderer plug-ins, and the `html_renderer` plug-in, which renders a digest as `<date>.html` with a contents list, reading times, and item metadata, referencing nothing outside the file.

# Contents

- **`src/DailyBriefing/digest.py`**: `Section` (title, non-empty items) and `Digest` (date, sections), each with a `reading_minutes` total. `Digest.date` rejects `datetime`.
- **`src/DailyBriefing/renderer.py`**: `RendererSpec.RenderDigest(digest, settings)` returns files by relative path, so a format may span several files.
- **`src/DailyBriefing/plugin_registry.py`**: registers `RendererSpec`.
- **`src/DailyBriefing/plugins/html_renderer.py`**: the renderer.
  - Contents and section headings show reading times (US-H1 AC1).
  - Each item shows source domain, author when known, date, reading time, and a link to the original (US-H1 AC2).
  - `text/plain` content is rendered as paragraphs; other media types fall back to the summary until extraction (roadmap PR 34) exists.
  - An empty digest renders a "Nothing was selected today." message.
- **`pyproject.toml`**: registers the `html_renderer` entry point.
- **`docs/decisions/0006-html-rendering.md`**: chooses stdlib string formatting with `html.escape` over Jinja2 and dominate/yattag.
- **`tests/conftest.py`**: `make_item` accepts `url`, `content`, `media_type`, and `author`.
- **`tests/digest_test.py`**, **`tests/plugins/html_renderer_test.py`**: cover reading-time totals, validation, discovery, escaping, and complete rendered output.
- **`docs/ROADMAP.md`**: roadmap PR 16 set to `Done (#16)`.

# Rationale

The `build` command (roadmap PR 18) needs a renderer to produce a first end-to-end digest. The page is small and fixed, so a templating dependency was not justified (decision record 0006); every value comes from content sources and is escaped explicitly. Offline readability (US-H2 AC1) rules out external stylesheets, scripts, fonts, and images.

# Consequences

- Each new value placed in the page must be escaped by hand; tests compare the complete output to catch omissions.
- Non-plain-text items show only their summary until content extraction is added.
- Styling, device-specific layouts (US-H3), or action marks (US-J1) are expected to prompt a move to Jinja2.
