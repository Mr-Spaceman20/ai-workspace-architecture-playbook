# Workspace Routing Map (AGENTS.md)

**Durable Root:** `<workspace-root>/`
**Local Runtime Root (Never Synced):** `<local-runtime-root>/` (`steno-active/`, `scratch/`, `To Be Deleted/`)

## Core Rules
1. Do not create new top-level folders without explicit owner approval.
2. Allowed top-level folders (9): `Projects/`, `Intake/`, `Wiki/`, `CONVERSATION_LOG/`, `Reports/`, `System/`, `_tools/`, `_sessions/`, `To Be Deleted/`. Create allowed folders only as needed (including `Wiki/` at first real ingest).
3. Never hard-delete files; use reversible domain-matched quarantine.
4. Load only the 2-3 files listed below for your task; skip everything else.

## Routing Table
| Task | Read These | Skip These | Skills / Tools |
|---|---|---|---|
| Workspace governance | `README_Main.md`, `INDEX.md` | `Reports/`, `CONVERSATION_LOG/` | — |
| Active project work | `Projects/<Project>/README.md` | Other projects, `Reports/` | Project skill |
| Process raw drops | `Intake/drop/`, `Wiki/index.md` | `CONVERSATION_LOG/`, `_sessions/` | `knowledge-radar` |
| Propose workspace fix | `WORKSPACE-IDEAS.md` | Active project folders | — |
