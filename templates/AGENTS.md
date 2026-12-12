# Workspace Routing Map (AGENTS.md)

**Purpose:** Single-screen routing map for this file-first AI engineering workspace.
**Durable Root (Zone A):** `<workspace-root>/`
**Local Runtime Root (Zone B, Never Synced):** `<local-runtime-root>/` (`active-recordings/`, `scratch/`, `To Be Deleted/`)

## Core Rules
1. Do not create new top-level folders without explicit owner approval.
2. Allowed top-level folders (9, created only as needed): `Projects/`, `Intake/`, `Wiki/`, `CONVERSATION_LOG/`, `Reports/`, `System/`, `_tools/`, `_sessions/`, `To Be Deleted/`.
3. Never hard-delete files; use reversible domain-matched quarantine (`To Be Deleted/` + `MANIFEST.csv`).
4. Start with the **Read These** column below; follow task-relevant or required links only; skip unrelated history; no plugin is required.

## Routing Table
| Task | Read These | Skip These | Tools / Commands |
|---|---|---|---|
| Workspace governance | `README_Main.md` (if present; create it when you need to record the workspace owner, approved storage roots, or local overrides; until then, `AGENTS.md` and the Engineering Operating Contract govern), `INDEX.md` (if present) | `Reports/`, `CONVERSATION_LOG/` | — |
| Active project work | `Projects/<Project>/README.md` | Other projects, `Reports/`, `Archive/` | — |
| Process raw drops | `Intake/drop/`, `Wiki/index.md` (if present) | `CONVERSATION_LOG/`, `_sessions/` | — |
| Workspace health | `_tools/workspace_health.py` | `CONVERSATION_LOG/`, `Reports/` | Run `py -3 _tools/workspace_health.py` (Windows) or `python3 _tools/workspace_health.py` (macOS/Linux) from the workspace root |
| Propose workspace fix | `WORKSPACE-IDEAS.md` | Active project folders | — |
