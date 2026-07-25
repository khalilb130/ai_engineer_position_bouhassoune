---
description: Consult the project's local notes and code graph before starting work.
applyTo: "**"
---

# Before starting a task in this repo

If these local aids are present (they are dev-only and gitignored, so they won't
exist in a fresh `apm install` — skip silently if absent), consult them first:

- **`vault/`** — Obsidian notes: architecture decisions, the API schema glossary,
  the JD-to-build mapping, and the dev journal. Read the relevant note(s) before
  changing related code, so decisions and rationale stay consistent.
- **`graphify-out/graph.json`** / **`graphify-out/GRAPH_REPORT.md`** — the code
  knowledge graph. Query it to locate code and understand relationships instead of
  guessing: `graphify query "<question>"`, `graphify path "A" "B"`,
  `graphify explain "X"`. Rebuild after significant edits with `graphify update .`.

These are working aids for developing this repo; they are not shipped to consumers.
