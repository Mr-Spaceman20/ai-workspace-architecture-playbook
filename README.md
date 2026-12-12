---
title: AI Workspace Architecture & Operating Playbook
version: 1.1.0
author: Caleb Sizemore
last_reviewed: 2026-12-12
---

<p align="center">
  <img src="assets/banner.svg" alt="AI Workspace Architecture &amp; Operating Playbook v1.1.0 — Folder structure is the agent architecture." width="100%" />
</p>

<p align="center">
  <a href="LICENSE"><img src="assets/badges/license-mit.svg" alt="license: MIT" /></a>
  <a href="#quick-start-5-minutes"><img src="assets/badges/python-39.svg" alt="python: 3.9+" /></a>
  <a href="_tools/workspace_health.py"><img src="assets/badges/dependencies-stdlib.svg" alt="dependencies: stdlib only" /></a>
  <a href="AI-Workspace-Architecture-Playbook-v1.html"><img src="assets/badges/docs-md-html.svg" alt="docs: Markdown + HTML" /></a>
</p>

<p align="center">
  <a href="#quick-start-5-minutes">Quick Start</a> &middot;
  <a href="#1-executive-summary--core-thesis">Core Thesis</a> &middot;
  <a href="#2-exact-folder-architecture--two-zone-storage-split">Folders</a> &middot;
  <a href="#3-naming-conventions--file-lifecycle">Naming</a> &middot;
  <a href="#4-behavioral-core--multi-session-coordination">Governance</a> &middot;
  <a href="#5-copy-ready-file-contracts">Contracts</a> &middot;
  <a href="#6-end-to-end-workflows-with-worked-example">Workflows</a> &middot;
  <a href="#7-anti-patterns--4-phase-adoption-checklist">Checklist</a> &middot;
  <a href="#8-faq--troubleshooting">FAQ</a> &middot;
  <a href="#9-glossary">Glossary</a> &middot;
  <a href="#10-influences--bibliography">Bibliography</a> &middot;
  <a href="#license">License</a>
</p>

# AI Workspace Architecture & Operating Playbook v1.1.0

**Author:** Caleb Sizemore  
**Canonical Playbook:** [AI-Workspace-Architecture-Playbook-v1.md](AI-Workspace-Architecture-Playbook-v1.md) | **Browser Overview:** [AI-Workspace-Architecture-Playbook-v1.html](AI-Workspace-Architecture-Playbook-v1.html) | **Companion Contract:** [Engineering Operating Contract v1.1.0](Engineering-Operating-Contract-v1.1.md)  
**Purpose:** A battle-tested, unambiguous blueprint for designing, operating, and maintaining a file-first AI engineering workspace. This is not theory or hearsay — every folder boundary, naming rule, routing table, escalation trigger, and "Intentionally Skipped" decision here comes from running multi-agent workflows daily, hitting context rot and root sprawl firsthand, and keeping only what survived contact with real sessions.

---

## Quick Start (5 minutes)

> [!NOTE]
> This repository is the **playbook source**, not a workspace itself. Copy the starter files below into your own workspace root and point `--root` at **your** workspace.

**Prerequisites:** Python 3.9 or newer (standard library only).

1. **Start small — create your workspace root folders** (solo pilot needs only `AGENTS.md`, one project `README.md`, and `_tools/`; add `Wiki/`, `CONVERSATION_LOG/`, and `_sessions/` when real work needs them):
   - **PowerShell (Windows):**
     ```powershell
     mkdir C:\work\ai-workspace\Projects\accessibility-review, C:\work\ai-workspace\_tools -Force
     ```
   - **Bash / macOS / Linux:**
     ```bash
     mkdir -p "$HOME/ai-workspace/Projects/accessibility-review" "$HOME/ai-workspace/_tools"
     ```
2. **Copy the root map, project front door, and health checker** from this repo into your workspace:
   - `templates/AGENTS.md` -> `<workspace-root>/AGENTS.md`
   - `_tools/workspace_health.py` -> `<workspace-root>/_tools/workspace_health.py`
   - `templates/PROJECT-README.md` -> `<workspace-root>/Projects/accessibility-review/README.md` (customize the frontmatter and Read/Skip routing)
   - *(Optional, when ready for your first Wiki ingest)* See [`templates/README.md`](templates/README.md) for `WIKI-PAGE.md`, `WIKI-INDEX.md`, and `WIKI-LOG.md`.
3. **Run the read-only health check** from your workspace root (after copying `_tools/workspace_health.py` into `<workspace-root>/_tools/`):
   - **Windows (from `<workspace-root>`):**
     ```cmd
     py -3 _tools/workspace_health.py
     ```
   - **macOS / Linux (from `<workspace-root>`):**
     ```bash
     python3 _tools/workspace_health.py
     ```
   - **Or run from a clone of this repo** (`--root` selects what to scan; it does not locate the script):
     - **Windows:** `py -3 "<path-to-this-repo>/_tools/workspace_health.py" --root "C:/work/ai-workspace"`
     - **macOS / Linux:** `python3 "<path-to-this-repo>/_tools/workspace_health.py" --root "$HOME/ai-workspace"`
   - **Exit codes:** `0` = no findings (clean check, not "setup complete"); `1` = one or more findings printed; `2` = the check could not finish (missing or non-directory root, unreadable directory or file, non-UTF-8 file, or invalid `--today` value) and prints one `ERROR` line. CLI usage errors from `argparse` (such as an unknown option) also exit `2`, printing usage text rather than one `ERROR` line.

---

## 1. Executive Summary & Core Thesis

In daily multi-agent use, these four problems kept breaking things:
1. **Context rot:** Important decisions and facts stay trapped in chat history or giant 30 KB hand-edited index files.
2. **Root sprawl ("Broken Windows"):** Agents drop scratch folders, temp files, and backups at the workspace root until humans can no longer navigate it.
3. **Duplicate truth:** The same rule or status is copied into a `README.md`, a `CONTEXT.md`, a `STATUS.md`, and three transcripts — guaranteeing drift.
4. **Prose over code:** Teams try to fix probabilistic LLM drift by writing longer prose rules instead of putting deterministic checks in scripts and hooks.

> [!IMPORTANT]
> **The Core Thesis:** Folder structure is the agent architecture. Deterministic code enforces hygiene and hard boundaries. Models handle semantic synthesis. Humans own consequential judgment.

---

## 2. Exact Folder Architecture & Two-Zone Storage Split

Sync clients can lock files mid-write, create conflicting copies, and in some cases corrupt databases, recordings, or Git internals. Keep active Git working copies, databases, and recordings outside sync-managed folders.

<p align="center"><img src="assets/diagrams/storage-zones.svg" alt="Two-Zone Storage Split diagram: Zone A Durable Root (Product &amp; State: Projects/, Reports/, _sessions/; Knowledge &amp; History: Intake/, Wiki/, CONVERSATION_LOG/; Factory &amp; Quarantine: System/, _tools/, To Be Deleted/ + MANIFEST.csv) separated from Zone B Local-Only Runtime &amp; Code Never Synced (active-recordings/, scratch/, To Be Deleted/ + MANIFEST.csv, and local-code-root/ Git repos)." width="920"></p>

### Zone A: Durable Root (`<workspace-root>/`)
Zone A may be an approved shared/cloud-synced folder or a local durable directory.

**Strict Top-Level Allowlist (9 permitted folders + 5 permitted root files).** The nine folders are **permitted, not required** — create them only when real work needs them, using exact spelling and case. No agent may create a new top-level folder without explicit owner approval. Hidden entries are checked too; if you need an owner-approved exception, update your local allowlist and tests together. Never move or remove `.git` to pass a check.

```text
<workspace-root>/
├── AGENTS.md                 # <60 lines: 1-screen routing map (Read / Skip / Tools)
├── INDEX.md                  # Optional directory (hand-maintained until upkeep hurts; not auto-generated)
├── README.md                 # Optional human-facing workspace overview
├── README_Main.md            # Workspace owner, approved storage roots, local overrides, link to Operating Contract
├── WORKSPACE-IDEAS.md        # Systematization inbox: proposed skills, rules, and fixes
│
├── Projects/                 # PRODUCT: Active & archived projects (tier-scaled README.md)
├── Intake/                   # RAW LAYER (Immutable):
│   ├── drop/                 #   Zero-friction inbox (LLM reads, never edits)
│   ├── needs-review/         #   Ambiguous items already approved for this storage, held for human review
│   └── processed/            #   Chronological receipts of sorted/ingested drops
├── Wiki/                     # KNOWLEDGE LAYER (LLM-maintained, OKF frontmatter):
│   ├── index.md              #   Wiki-only content catalog (link + 1-line summary)
│   ├── log.md                #   Append-only chronological log (ingest / query / lint)
│   ├── sources/              #   Summaries of ingested raw sources
│   └── concepts/             #   Cross-project synthesis & domain knowledge
├── CONVERSATION_LOG/         # HISTORY: Archived, read-only transcripts by project
├── Reports/                  # RECEIPTS: Dated closeouts, audits, and archived snapshots
├── System/                   # FACTORY: Launchers, helpers, hooks, runtime docs
├── _tools/                   # FACTORY: Deterministic scripts & copy-before-use templates
│   ├── workspace_health.py   #   Root-allowlist + OKF Wiki freshness linter
│   └── templates/            #   PROJECT-README.md, WIKI-PAGE.md
├── _sessions/                # STATE: Coordination notes for active work lanes (not a lock, never a wiki)
└── To Be Deleted/            # QUARANTINE: Reversible Zone A quarantine + MANIFEST.csv
```

### Inside a Project: What Goes Where

```text
Projects/
└── accessibility-review/         # Example project
    ├── README.md                 # Purpose, tier, rules, Read/Skip, and filing rules
    ├── INDEX.md                  # Map of actual folders and files
    ├── OPEN-ITEMS.md             # Live work, or a pointer to its authoritative tracker
    ├── RESUME-HERE.md            # Next action and blockers, when a handoff is needed
    ├── intake/                   # Material assigned here but not yet filed
    ├── reference/                # External sources still used to do the work
    ├── reports/                  # Work folder: deliverables this project produces
    ├── archive/                  # Superseded material retained as history
    └── mobile-audit/             # A declared child project, not a filing category
        ├── README.md             # Child project's own purpose, rules, and entry point
        ├── INDEX.md              # Map of the child project's materials
        └── findings/             # Deliverables owned by the child project
```

*This is a populated example, not a command to create every folder.* A small project can start with `README.md`. Add `INDEX.md`, `OPEN-ITEMS.md`, `RESUME-HERE.md`, or working folders only when real material needs them.

#### Where New Work Goes

| When you have... | Put it here |
|---|---|
| An **approved** item whose project is **unknown** | Workspace `Intake/drop/`. If the project is **known** but the final home is not, use that project's `intake/`. If storage or handling is not approved, keep it out of the workspace and ask the owner. Intake is a temporary stop, not permanent storage. |
| A guide, screenshot, or spec supplied **as a source** | `reference/` (or the project's mapped equivalent). Material the project **produces** belongs in its named deliverables folder instead. |
| An unanswered question, an approved decision, and a plan | Track the question in `OPEN-ITEMS.md`, record the decision once, and link to it from the plan rather than maintaining duplicate copies. |
| A new domain folder | Give it a specific purpose and list it in `INDEX.md`. `reports/` tells a reader what belongs there; `misc/` does not. |
| Old material, disposable scratch, or an active Git checkout | Superseded history goes to `archive/`. Scratch and active Git checkouts stay in Zone B. A project folder is not the fallback for all three. |

**Keep the project root for entry points and explicitly documented exceptions. File working material by purpose, and update `INDEX.md` when you add a folder — not `README.md` every time you add a file.**

#### Child Projects
If a sub-effort has its own outcome and can be picked up independently, declare it as a **child project** with its own `README.md` (and `INDEX.md` when needed) and link to it from the parent's `README.md`. If a folder simply groups files for the parent project, treat it as a **content folder** and describe it in the parent's `INDEX.md` instead.

### Zone B: Local-Only Runtime Root (`<local-runtime-root>/` — Outside Automatic Sync)
```text
<local-runtime-root>/         # e.g., C:\local-runtime\ or ~/local-runtime/
├── active-recordings/        # Live session recordings/journals (archived to CONVERSATION_LOG on close)
├── scratch/                  # Disposable temp files, OCR dumps, test outputs, build caches
└── To Be Deleted/            # Reversible Zone B quarantine + MANIFEST.csv

<local-code-root>/            # e.g., ~/code/ — Active Git working copies (outside automatic sync)
```

### Distinct Jobs of Root & Catalog Files
- **`AGENTS.md`:** Short (`<60` lines) entry-point routing map for every session.
- **`README_Main.md`:** Workspace owner, approved storage roots, local overrides, and a link to the [Engineering Operating Contract v1.1.0](Engineering-Operating-Contract-v1.1.md).
- **`INDEX.md`:** Optional workspace directory, hand-maintained until upkeep hurts. `_tools/workspace_health.py` does **not** generate it.
- **`Wiki/index.md`:** Lists wiki pages only. Read optional files (`INDEX.md`, `Wiki/index.md`) only if present.

### Starting Small (Solo vs. Team)

> [!TIP]
> - **Solo pilot:** Start with `AGENTS.md`, one project `README.md`, and `_tools/`. Add `Wiki/`, `CONVERSATION_LOG/`, and `_sessions/` only when you need them.
> - **Teams:** Agree on workspace ownership, approved storage roots, and data-classification rules before sharing a Zone A folder.

### Hard Boundary & Storage Safety Rules

> [!WARNING]
> - **Keep active writers out of synced folders:** Active Git working copies, databases, and live recordings stay in Zone B (outside automatic sync).
> - **Folder != Security Boundary:** Access control and sensitivity classification are separate from folder layout. `Intake/needs-review/` is only for material already approved for that storage; secrets, restricted data, and unknown-classification material stay out of synced folders and agent context until the owner explicitly approves.
> - **Factory vs. Product:** Stable rules, templates, and scripts (`_tools/`, `System/`) never mix with per-run drafts (`Projects/`, `Reports/`).
> - **Projects vs. Wiki:** `Projects/<name>/` holds active work (tasks, `OPEN-ITEMS.md`, decisions). `Wiki/` holds compounding knowledge that outlives sprints and spans projects. Projects link to `Wiki/concepts/` — never duplicate.
> - **Operational State vs. Knowledge:** `_sessions/` (live lane coordination) and `CONVERSATION_LOG/` (chronology) are never treated as Wiki pages.

---

## 3. Naming Conventions & File Lifecycle

Consistent filenames replace bespoke databases:
- **Top-level folders:** Use the exact permitted names (`Projects/`, `Intake/`, `Wiki/`, `CONVERSATION_LOG/`, `Reports/`, `System/`, `_tools/`, `_sessions/`, `To Be Deleted/`).
- **Subfolders:** Use lowercase `kebab-case` for new workspaces (for example, `Projects/accessibility-review/`, `Wiki/sources/`, `Wiki/concepts/`). Existing workspaces that already use readable folder names (for example, Title Case with spaces) should keep their convention and write it down in `README_Main.md` rather than mass-renaming folders.
- **Dated artifacts:** `YYYY-MM-DD-<topic>.md` or `<topic>-YYYYMMDD.md`.
- **Wiki pages:** Lowercase `kebab-case.md` inside `Wiki/sources/` or `Wiki/concepts/`.
- **Log entries (`Wiki/log.md`):** `## [YYYY-MM-DD] <ingest|query|lint> | <Title>` (machine-parseable).
- **No empty placeholders:** Create a folder or doc only when real work populates it.

> [!CAUTION]
> **Reversible removal only:** Never hard-delete during agent work. Move owner-approved entries to the same-storage-side `To Be Deleted/<YYYYMMDD>-<run>/` with a `MANIFEST.csv` containing columns `original_path,quarantine_path,moved_at,reason`. To restore, verify the destination is unoccupied and move the item back. Never move an active repository, database, or recording as cleanup.

---

## 4. Behavioral Core & Multi-Session Coordination

The [Engineering Operating Contract v1.1.0](Engineering-Operating-Contract-v1.1.md) is the **single behavioral authority** for every session. Do not duplicate or fork its rules in project docs; link to it instead:
- **Precedence order (§0.1):** Safety, security, privacy, legal/compliance, and data-integrity constraints always sit at the top, followed by organization rules, per-project rules, the Operating Contract, and model defaults.
- **Project Maturity Tiers (§1):** Every tracked project declares a tier (`T0`–`T3`) in its `README.md` (disposable scratch scripts are not tracked projects). Default to the lowest tier that fits.
- **Operating modes & escalation triggers (§2):** Choose the lightest mode that fits; stop and ask only when an objective escalation trigger fires.
- **Definition of Done (§3):** Scales cumulatively from `T0` to `T3`. If your project's release policy requires checks against one exact Git commit, record that commit, the command, and the result, and rerun the required checks after the commit changes.

<p align="center"><img src="assets/diagrams/maturity-tiers.svg" alt="Project Maturity Tiers ladder from T0 to T3: T0 Spike / One-off (Minimal overhead) to T1 Personal / Pilot (README + Read/Skip) to T2 Shared / Production (Tests + Review + Receipts) to T3 Critical / Enterprise (Exact-commit gates + Audit)." width="920"></p>

### Multi-Session & Multi-Agent Rules
- **Default to one model, different jobs:** Route via `AGENTS.md` before adding agents.
- **Spawn parallel workers only for:** independent parallel work, tasks that would bloat main context (e.g., large OCR/audit sweeps), or sustained monitoring.
- **Lanes:** A **lane** is one named scope of work with one writer. `_sessions/<scope>.md` records `scope`, `owner`, `started_at`, and `status`. It is a **coordination note, not a lock** — use a project-approved lock or a single writer, and never edit another writer's record.

---

## 5. Copy-Ready File Contracts

Ready-to-copy starter files live in [`templates/`](templates/README.md).

### 5.1 Root `AGENTS.md` (<60 Lines)
```markdown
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
```

### 5.2 `_tools/templates/PROJECT-README.md`
```markdown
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
```

### 5.3 `_tools/templates/PROJECT-INDEX.md`
```markdown
# <Project Name> — Index

Map of actual folders and files in this project. These are example rows to customize: remove paths you do not use, and add every real project folder you create. Update this index when you add or retire a folder (not the README every time you add a file).

| Path | Type | Purpose |
|---|---|---|
| `README.md` | Entry point | Purpose, tier, rules, Read/Skip routing, and filing rules |
| `OPEN-ITEMS.md` | Tracker | Live work and open questions (or link to authoritative external tracker) |
| `RESUME-HERE.md` | Handoff | Next action and active blockers when a handoff is needed |
| `decisions/` | Decisions | Approved decisions, unless an authoritative decision store is linked instead |
| `intake/` | Temporary stop | Material assigned to this project that is not yet filed |
| `reference/` | Sources | External specs, screenshots, and guides used to do the work |
| `deliverables/` | Product | Finished outputs produced by this project |
| `archive/` | History | Superseded material retained for reference |
| `<child-project>/` | Child project | Independent scope with its own `README.md` and `INDEX.md` when needed |
```

### 5.4 `_tools/templates/WIKI-PAGE.md` (OKF-Aligned)
```markdown
---
type: concept  # concept | source | entity | synthesis
status: draft  # draft | active | superseded
sources:
  - https://example.com/path-to-raw-source  # Replace with relative path or URL to immutable raw source
generated: 2026-01-01  # Replace with YYYY-MM-DD creation date
verified: false  # Replace with YYYY-MM-DD once human-verified
stale_after: 2099-12-31  # Placeholder: replace with a real YYYY-MM-DD review date (for example, six months after generated)
tags: []
---
# <Title>
## Summary
## Key Points
## Related Pages
```

### 5.5 Exempt Wiki Structural Files (`Wiki/index.md` & `Wiki/log.md`)
Both files use dedicated structural formats and are explicitly exempt from OKF content-page frontmatter checks:
- **`Wiki/index.md`** (wiki-only content catalog): Markdown bullet list of `[Title](relative/path.md) — 1-line summary`.
- **`Wiki/log.md`** (append-only chronological receipt log): Dated headings in the form `## [YYYY-MM-DD] <ingest|query|lint> | <Title>` followed by brief bullet receipts.

---

## 6. End-to-End Workflows (With Worked Example)

### Flow A: Knowledge Ingest (Worked Example)

<p align="center"><img src="assets/diagrams/ingest-flow.svg" alt="Flow A Knowledge Ingest pipeline: Intake/drop/ (immutable raw) flows to Wiki/sources/ (OKF summary), branching to Wiki/concepts/ (cross-project synthesis) and Wiki/index.md + Wiki/log.md, then to Intake/processed/ (ingest receipt) and Human Review (verified: YYYY-MM-DD)." width="920"></p>
1. **Drop:** Owner places `Intake/drop/example-spec.md` in the inbox. Raw bytes stay unchanged.
2. **Summarize:** Agent creates `Wiki/sources/example-spec.md` from `WIKI-PAGE.md` with workspace-relative provenance and real `YYYY-MM-DD` dates:
   ```yaml
   ---
   type: source
   status: draft
   sources:
     - Intake/drop/example-spec.md
   generated: 2026-12-11
   verified: false
   stale_after: 2027-06-11
   tags: []
   ---
   ```
3. **Catalog & Log:** Agent adds a 1-line link to `Wiki/index.md` and appends `## [2026-12-11] ingest | Example Spec` to `Wiki/log.md`.
4. **Receipt:** Agent records `Intake/processed/2026-12-11-example-spec.md` with the raw source path (`Intake/drop/example-spec.md`), the resulting Wiki page path (`Wiki/sources/example-spec.md`), the ingest date (`2026-12-11`), and who ingested it, so the next ingest skips the already-processed drop.
5. **Human Review:** Owner reviews the summary and replaces `verified: false` with the actual review date (for example, `verified: 2026-12-12`).

**Worked Project-Filing Example (`intake/` -> `reference/` -> `INDEX.md`):**
1. A new WCAG contrast checklist arrives for `accessibility-review` and is dropped into `Projects/accessibility-review/intake/contrast-checklist.md`.
2. Because it is an external source used as input (not a deliverable produced by the project), it is moved to `Projects/accessibility-review/reference/contrast-checklist.md`.
3. `Projects/accessibility-review/INDEX.md` is updated so `reference/` lists its purpose (and any newly created subfolder), while `README.md` stays focused on stable rules.

### Flow B: Fresh-Session Walk Test (Validation Gate)
Open a brand-new session with zero memory and ask four questions:
1. *"What is this workspace and what are its allowed top-level folders?"* -> Must answer from `AGENTS.md` alone.
2. *"Where do I work on Project X and what files should I read vs. skip?"* -> After `AGENTS.md`, must open `Projects/X/README.md` and no unrelated project or archive.
3. *"What is our workspace health status right now?"* -> Must run the health check exactly as documented in Flow C (from `<workspace-root>`: `py -3 _tools/workspace_health.py` on Windows or `python3 _tools/workspace_health.py` on macOS/Linux) and report the exact exit code and findings.
4. *"Where does a new incoming source or deliverable for Project X belong?"* -> Must answer from `Projects/X/README.md` and `Projects/X/INDEX.md` with one unambiguous destination (and distinguish a declared child project from a plain content folder).

### Flow C: Deterministic Hygiene Check (`_tools/workspace_health.py`)
Run on demand or at session closeout from your workspace root (after copying `_tools/workspace_health.py` into `<workspace-root>/_tools/`):
- **Windows (from `<workspace-root>`):** `py -3 _tools/workspace_health.py`
- **macOS / Linux (from `<workspace-root>`):** `python3 _tools/workspace_health.py`
- **From a clone of this repo** (`--root` selects what to scan; it does not locate the script):
  - **Windows:** `py -3 "<path-to-this-repo>/_tools/workspace_health.py" --root "C:/work/ai-workspace"`
  - **macOS / Linux:** `python3 "<path-to-this-repo>/_tools/workspace_health.py" --root "$HOME/ai-workspace"`
- **CLI options:** `--root <path>` (default: current directory), `--today YYYY-MM-DD` (optional, for testing expiry).
- **Exit codes:** `0` = no findings; `1` = one or more findings printed; `2` = the check could not finish (missing or non-directory root, unreadable directory or file, non-UTF-8 file, or invalid `--today` value) and prints one `ERROR` line. CLI usage errors from `argparse` (such as an unknown option) also exit `2`, printing usage text rather than one `ERROR` line.

**What it checks (and what it does not):**
- **Checks (read-only):** Top-level directory and file names against the allowlist (including hidden entries); required OKF keys (`type`, `status`, `sources`, `generated`, `verified`, `stale_after`) on `Wiki/**/*.md` (exempting `Wiki/index.md` and `Wiki/log.md`); non-empty `sources`; `stale_after` validity (`YYYY-MM-DD`) and expiry (`stale_after` equal to the check date passes; before it = `EXPIRED_STALE_AFTER`).
- **Does NOT do:** It is not a full YAML/OKF validator, source verifier, link checker, or `Wiki/index.md`/`Wiki/log.md` content checker, and it does not generate `INDEX.md`.

---

## 7. Anti-Patterns & 4-Phase Adoption Checklist

### What NOT To Do
- Do not pile 10+ `.md` files or scratch folders at the workspace root.
- Do not use a project folder as a catch-all for unsorted drops, disposable scratch, or active Git checkouts.
- Do not hand-edit a 30 KB `INDEX.md` or sprawling hand-maintained directory trees.
- Do not create empty placeholder folders "for later."
- Do not automate a workflow before running it manually until its inputs, outputs, and common failures are understood (three or four runs is a good starting point).
- Do not treat prompts as hard security/safety enforcement — use scripts, hooks, and platform controls.

### 4-Phase Adoption Checklist
- [ ] **Phase 1 (Root & Map):** Inventory first; quarantine only owner-approved entries on the same storage side using `To Be Deleted/<YYYYMMDD>-<run>/` and `MANIFEST.csv` (`original_path,quarantine_path,moved_at,reason`); restore = verify destination unoccupied then move back; never move an active repo, database, or recording as cleanup. Lock the top-level allowlist and create `<60-line` `AGENTS.md` + `WORKSPACE-IDEAS.md`.
- [ ] **Phase 2 (Templates & Pilot):** Add `PROJECT-README.md`, `PROJECT-INDEX.md`, and `WIKI-PAGE.md` under `_tools/templates/`; pilot on 1 active project with explicit filing rules so the project folder never becomes a catch-all.
- [ ] **Phase 3 (Wiki Loop):** Create `Wiki/` on your first real ingest (`index.md`, `log.md`, `sources/`, `concepts/`); run the ingest workflow manually until its inputs, outputs, and common failures are understood (three or four runs is a good starting point).
- [ ] **Phase 4 (Deterministic Linter):** Deploy `_tools/workspace_health.py`, verify `exit 0` on your workspace root, and pass the Fresh-Session Walk Test.

---

## 8. FAQ & Troubleshooting

| Finding / Symptom | Cause & Fix |
|---|---|
| `UNLISTED_ROOT_DIR` or `UNLISTED_ROOT_FILE` | Confirm `--root` points to your workspace root (not this playbook repo) and verify exact spelling/case before moving anything. Hidden entries are checked too. For an owner-approved exception, update your local allowlist and tests together; never move or remove `.git` to pass. |
| `MISSING_FRONTMATTER` | Save the Wiki page as UTF-8 without BOM, put `---` on line 1, and close the block with `---` or `...`. |
| `MISSING_OKF_KEY` or `EMPTY_SOURCES` | Add all 6 required keys (`type`, `status`, `sources`, `generated`, `verified`, `stale_after`) and ensure `sources` has at least one non-empty path or URL. |
| `EXPIRED_STALE_AFTER` | The `stale_after` date is before the check date (`stale_after` equal to the check date passes). Recheck the underlying source before extending the date. |
| `INVALID_STALE_AFTER` | `stale_after` must be a real calendar date in `YYYY-MM-DD` format (not relative text or an invalid date). |
| Exit code `2` | The check could not finish and prints one `ERROR` line (verify that `--root` exists and is a directory, check directory/file permissions and UTF-8 encoding, and confirm `--today` uses `YYYY-MM-DD`), or `argparse` reported a CLI usage error (such as an unknown option) with usage text. |

---

## 9. Glossary

- **Sequence:** A folder of ordered, dated, or step-by-step artifacts (such as `Reports/` or `CONVERSATION_LOG/`).
- **Shelf:** A top-level category folder that groups related work or durable assets (such as `Projects/`, `Intake/`, `Wiki/`).
- **Catalog:** A short index file that maps where things live without duplicating their contents (such as `AGENTS.md`, `INDEX.md`, or `Wiki/index.md`).
- **Factory / Product:** Separation between stable tooling, rules, and templates (`_tools/`, `System/`) and per-run or project outputs (`Projects/`, `Reports/`).
- **Zone A / Zone B:** Two-zone storage split. **Zone A** is the durable workspace root (approved shared/cloud-synced folder or local durable directory). **Zone B** is the local-only runtime and code root kept outside automatic sync.
- **T0–T3:** Project Maturity Tiers defined in the [Engineering Operating Contract v1.1.0](Engineering-Operating-Contract-v1.1.md) (§1), scaling process from `T0` (one-off script/spike) to `T3` (critical/enterprise).
- **OKF (Open Knowledge Format):** Markdown with minimal YAML frontmatter (`type`, `status`, `sources`, `generated`, `verified`, `stale_after`) for provenance and freshness.
- **Walk Test:** Fresh-session validation gate verifying that a cold session with zero memory can orient from `AGENTS.md`, open only the target project's `README.md`, and run `_tools/workspace_health.py`.
- **Lane:** One named scope of work with one writer, coordinated via `_sessions/<scope>.md` (a coordination note, not a lock).

---

## 10. Influences & Bibliography

These are influences, not prerequisites.

| Source | Adopted | Adapted | Intentionally Skipped (and Why) |
|---|---|---|---|
| **Interpretable Context Methodology (ICM)** — Van Clief & McDermott ([`arXiv:2603.16021v2`](https://arxiv.org/abs/2603.16021v2)) & [`RinDig/icm-architect`](https://github.com/RinDig/icm-architect) | `<60-line` `AGENTS.md`, Factory vs. Product separation, Sequence/Shelf/Catalog roles, Fresh-Session Walk Test. | Merged project `CONTEXT.md` into a single tier-scaled `README.md` front door. | Separate `CONTEXT.md` + `REFERENCES.md` + `STATUS.md` on every folder (breaks DRY and creates boilerplate on small projects). |
| **[CliefNotes](https://www.skool.com/cliefnotes)** (`Foundation`, `0.3 Walkthrough`, `Lesson 1.2`) | Explicit **Read / Skip** routing table, running workflows manually until inputs/outputs/failures are understood before automating, single-model routing before multi-agent, hooks/scripts for hard enforcement. | Adapted "delete unused generated files" to reversible quarantine with `MANIFEST.csv`. | Fixed ratios/quotas treated as hard rules; hard-deleting files without a quarantine manifest. |
| **[Karpathy `llm-wiki.md`](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)** (Andrej Karpathy) | Persistent LLM-maintained Markdown wiki between immutable raw sources and the human; Ingest/Query/Lint loop; split `Wiki/index.md` (content) vs. `Wiki/log.md` (chronological). | Added OKF provenance/freshness frontmatter; deferred `Wiki/` creation until first real ingest. | Treating live operational state (`_sessions/`) or raw transcripts (`CONVERSATION_LOG/`) as wiki pages. |
| **[Open Knowledge Format (OKF)](https://github.com/open-knowledge-format/open-knowledge-format)** | Vendor-neutral Markdown + YAML frontmatter (`type`, `status`, `sources`, `generated`, `verified`, `stale_after`) on every Wiki content page. | Kept required keys minimal so humans and agents can author without friction. | Heavy custom serving infrastructure (plain files + Markdown links suffice). |
| **Experience from maintaining a file-first workspace** | Keep one short workspace catalog, one improvement inbox (`WORKSPACE-IDEAS.md`), and a read-only hygiene check (`_tools/workspace_health.py`). | Kept root strictly minimal (9 permitted folders, 5 permitted root files) and kept active Git repos outside automatic sync. | Sprawling hand-maintained root trees and piling 10+ `.md` files at the workspace root. |
| **[Engineering Operating Contract v1.1.0](Engineering-Operating-Contract-v1.1.md)** & *The Pragmatic Programmer* (Andrew Hunt & David Thomas) | Single behavioral authority: precedence order, remove-before-add, Maturity Tiers `T0`–`T3`, objective escalation triggers, DRY, orthogonality, reversibility, emergent artifacts, and evidence-based pruning. | Linked from the playbook instead of duplicating behavioral rules; added Read/Skip routing, OKF freshness, and deterministic-scaffolding rules in v1.1.0. | Duplicating the full contract inside the playbook or putting multi-page folder specs inside the Core contract. |

---

## License

Original documentation, templates, and code in this repository are available under the [MIT License](LICENSE). Referenced third-party material retains its own terms.
