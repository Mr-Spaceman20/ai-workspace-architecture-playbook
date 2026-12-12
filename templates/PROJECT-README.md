---
project: <Project Name>
tier: T1  # T0 | T1 | T2 | T3
status: active  # active | paused | archived
owner: <Owner>
last_verified: YYYY-MM-DD
---
# <Project Name>
## Purpose & Goal
- **What this is:** 1-2 sentences.
- **What good looks like:** Acceptance criteria.
- **What to avoid:** Known traps.
## Routing (Read / Skip)
- **Read first:** `README.md`, `INDEX.md` (if present), `OPEN-ITEMS.md` (or the authoritative task/decision list, if one exists)
- **Skip by default:** `archive/`, old receipts, raw transcripts
- **Code repo:** `<local-code-root>/<repo>`
- **Wiki links:** For a top-level project, use `../../Wiki/concepts/<relevant-concept>.md`; adjust the relative path for nested child projects.
## Where New Work Goes
| Material | Put it here |
|---|---|
| Approved item known to belong to this project | `intake/` (temporary stop, not permanent storage); if storage or handling is not approved, keep it out and ask the owner. |
| External source, screenshot, or spec used as input | `reference/` |
| Recorded decision governing this project | `decisions/` (or link to the authoritative decision store) |
| Deliverable produced by this project | Named deliverables folder (listed in `INDEX.md`) |
| Superseded history | `archive/` |
## Child Projects
- List declared child projects here with a link to each child's `README.md` (and `INDEX.md` when needed), or `None` if this project has no child projects.
- Plain content folders that only group files belong in `INDEX.md`, not here.
