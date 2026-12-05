# 0006. HTML rendering

Status: Accepted · Date: 2026-12-05 · Stories: US-A1, US-H1, US-H2

## Context

The first renderer turns a digest into HTML ([architecture §3.2](../ARCHITECTURE.md#32-plug-in-types)):

- The digest is grouped by topic, with a table of contents and reading times for each section and item (US-H1 AC1).
- Each item shows its title, source domain, author when known, date, and a link to the original (US-H1 AC2).
- Opening and reading the output needs no network access, so it may reference no external stylesheets, scripts, fonts, or images (US-H2 AC1).
- Every value placed in the page comes from content sources and must be escaped.
- The page structure is small and fixed: a heading, a contents list, and one section per topic.

## Options

| Option                                      | Reuse or build | Fit                                                                       | Gaps                                                                        |
| ------------------------------------------- | -------------- | ------------------------------------------------------------------------- | --------------------------------------------------------------------------- |
| Jinja2                                      | Reuse          | Mature templating with autoescaping; templates separate markup from code. | A dependency and a template file for a page of a few fixed elements.        |
| Python string formatting with `html.escape` | Reuse (stdlib) | No dependency; escaping is explicit at each value.                        | An unescaped value is not caught automatically; markup and code are mixed.  |
| dominate / yattag                           | Reuse          | Builds markup from Python objects, escaping text by default.              | A dependency with a smaller user base than Jinja2, for the same small page. |

## Decision

Python string formatting with `html.escape`, in the `html_renderer` plug-in. Every text value passes through `html.escape`; item links are safe in `href` because items accept only absolute http and https URLs. The page references nothing outside itself.

## Consequences

- No dependency is added; the renderer is one module.
- Each new value placed in the page must be escaped by hand, and tests compare the complete output to catch omissions.
- Revisit, most likely in favor of Jinja2, when the page gains styling, layout variants per device class (US-H3 AC2), or action marks (US-J1), where templates would be easier to maintain than inline strings.
