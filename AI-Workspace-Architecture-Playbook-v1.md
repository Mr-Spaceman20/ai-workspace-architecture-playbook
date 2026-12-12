---
title: AI Workspace Architecture & Operating Playbook
version: 1.0.0
author: Caleb Sizemore
date: 2026-12-11
---

# AI Workspace Architecture & Operating Playbook (v1.0)

**Author:** Caleb Sizemore  
**Companion Contract:** [Engineering Operating Contract v1.1](Engineering-Operating-Contract-v1.1.md)  
**Purpose:** A battle-tested, unambiguous blueprint for designing, operating, and maintaining a file-first AI engineering workspace. This is not theory or hearsay — every folder boundary, naming rule, routing table, escalation trigger, and "Intentionally Skipped" decision here comes from running multi-agent workflows daily, hitting context rot and root sprawl firsthand, and keeping only what survived contact with real sessions.

---

## Quick Start (5 minutes)

> **Note:** This repository is the **playbook source**, not a workspace itself. Copy the starter files below into your own workspace root and run the linter there.

**Prerequisites:** Python 3.9+ (stdlib only, zero third-party dependencies).

1. **Create your workspace root folders** (start with the core shelves; create `Wiki/` on your first real ingest):
   - **PowerShell:**
     ```powershell
     mkdir my-workspace; cd my-workspace; mkdir Projects, Intake, Reports, System, _tools, _sessions, "To Be Deleted"
     ```
   - **Bash / macOS / Linux:**
     ```bash
     mkdir -p my-workspace/{Projects,Intake,Reports,System,_tools,_sessions,"To Be Deleted"} && cd my-workspace
     ```
2. **Copy the root map and linter** from this repo into your new workspace:
   - `templates/AGENTS.md` -> `<workspace-root>/AGENTS.md`
   - `_tools/workspace_health.py` -> `<workspace-root>/_tools/workspace_health.py`
3. **Seed your first project front door:**
   - Copy `templates/PROJECT-README.md` -> `<workspace-root>/Projects/MyFirstProject/README.md` (and customize the frontmatter and Read/Skip routing).
   - *(Optional, when ready for your first Wiki ingest)* See [`templates/README.md`](templates/README.md) for `WIKI-PAGE.md`, `WIKI-INDEX.md`, and `WIKI-LOG.md`.
4. **Verify from your workspace root** (expect exit `0`):
   ```bash
   python _tools/workspace_health.py
   # Expected: OK: workspace health check passed (0 findings).
   ```

---

## 1. Executive Summary & Core Thesis

Most AI workflows fail at scale for four predictable reasons:
1. **Context rot:** Important decisions and facts stay trapped in chat history or giant 30 KB hand-edited index files.
2. **Root sprawl ("Broken Windows"):** Agents drop scratch folders, temp files, and backups at the workspace root until humans can no longer navigate it.
3. **Duplicate truth:** The same rule or status is copied into a `README.md`, a `CONTEXT.md`, a `STATUS.md`, and three transcripts — guaranteeing drift.
4. **Prose over code:** Teams try to fix probabilistic LLM drift by writing longer prose rules instead of putting deterministic checks in scripts and hooks.

**The Core Thesis:**
> **Folder structure is the agent architecture. Deterministic code enforces hygiene and hard boundaries. Models handle semantic synthesis. Humans own consequential judgment.**

---

## 2. Foundational Sources — Adopted, Adapted, and Skipped

| Source | Core Contribution | Adopted | Adapted | Intentionally Skipped (and Why) |
|---|---|---|---|---|
| **ICM (`arXiv:2603.16021v2`, Van Clief & McDermott) + `RinDig/icm-architect`** | Folder structure as agent architecture (10 invariants, Sequence/Shelf/Catalog, Walk Test). | 1-screen `AGENTS.md` (<60 lines), Factory vs. Product separation, script-generated indexes, Fresh-Session Walk Test, `catalog/contract/factory/product/dead` audit. | Merged project `CONTEXT.md` into a single tier-scaled `README.md` front door. | Separate `CONTEXT.md` + `REFERENCES.md` + `STATUS.md` on every folder (breaks DRY and creates boilerplate on small projects). |
| **CliefNotes (Foundation, `0.3 Walkthrough`, `Lesson 1.2`)** | Map -> Rooms -> Tools; start with the job; deterministic error-correction around probabilistic LLMs. | Explicit **Read / Skip** routing table, automate only after 3–4 manual runs, single-model routing before multi-agent, hooks for hard enforcement. | Adapted "delete unused generated files" to reversible quarantine. | Blindly treating 60/30/10 as a fixed quota; hard-deleting files without a quarantine manifest. |
| **Karpathy `llm-wiki.md`** | Persistent, compounding LLM-maintained Markdown wiki between immutable raw sources and the human. | 3 layers (Raw -> Wiki -> Schema), 3 operations (Ingest, Query, Lint), split `index.md` (content) vs. `log.md` (chronological). | Added OKF trust/freshness frontmatter; deferred empty `Wiki/` creation until first real ingest. | Treating live operational state or raw transcripts as wiki pages. |
| **Open Knowledge Format (OKF)** | Vendor-neutral Markdown + YAML frontmatter with queryable provenance and freshness. | `type`, `status`, `sources`, `generated`, `verified`, `stale_after` frontmatter on every Wiki page. | Kept required keys minimal so humans and agents can author without friction. | Heavy custom serving infrastructure (plain files + Markdown links suffice). |
| **`PM-Workspace` Patterns** | Practical root-truth and status-lint Python scripts + `WORKSPACE-IDEAS.md` inbox. | `WORKSPACE-IDEAS.md` systematization inbox; deterministic `_tools/workspace_health.py`. | Kept root strictly minimal instead of piling 13+ `.md` files at root. | 558-line hand-maintained `SYSTEM.md` tree; active Git repos inside cloud-synced root. |
| **[Engineering Operating Contract v1.1](Engineering-Operating-Contract-v1.1.md) + The Pragmatic Programmer** | Behavioral core: remove before add, Maturity Tiers T0–T3, DRY, orthogonality, reversibility. | Precedence order, objective escalation triggers, T0–T3 Definition of Done, emergent artifacts, friction-log pruning. | Added ICM Read/Skip routing, OKF freshness fields, and deterministic-scaffolding rule in v1.1. | Multi-page reference architecture inside the core contract (core must stay <= 2 pages). |

---

## 3. Exact Folder Architecture & Two-Zone Storage Split

Never mix active runtime/Git writes with cloud-synced durable documents (sync locks corrupt live databases, recordings, and `.git` trees).

### Zone A: Cloud-Synced Durable Root (`<workspace-root>/`)
**Strict Top-Level Allowlist (9 visible folders + minimal root files).** No agent may create a new top-level folder without explicit owner approval. Allowed folders can be created as needed (including `Wiki/` at first real ingest).

```text
<workspace-root>/
├── AGENTS.md                 # <60 lines: 1-screen routing map (Read / Skip / Skills)
├── INDEX.md                  # Concise, script-generated catalog (never hand-edited)
├── README_Main.md            # Deep workspace governance (linked from AGENTS.md)
├── WORKSPACE-IDEAS.md        # Systematization inbox: AI-proposed skills/rules/fixes
│
├── Projects/                 # PRODUCT: Active & archived projects (tier-scaled README.md)
├── Intake/                   # RAW LAYER (Immutable):
│   ├── drop/                 #   Single zero-friction inbox (LLM reads, never edits)
│   ├── needs-review/         #   Sensitive, restricted, or ambiguous items held for human
│   └── processed/            #   Chronological receipts of sorted/ingested drops
├── Wiki/                     # KNOWLEDGE LAYER (LLM-maintained, OKF frontmatter):
│   ├── index.md              #   Content catalog (link + 1-line summary)
│   ├── log.md                #   Append-only chronological log (ingest / query / lint)
│   ├── sources/              #   Summaries of ingested raw sources
│   └── concepts/             #   Cross-project synthesis & domain knowledge
├── CONVERSATION_LOG/         # HISTORY: Archived, read-only transcripts by project
├── Reports/                  # RECEIPTS: Dated closeouts, audits, and archived snapshots
├── System/                   # FACTORY: Launchers, helpers, hooks, runtime docs
├── _tools/                   # FACTORY: Deterministic scripts & copy-before-use templates
│   ├── workspace_health.py   #   Root-allowlist + OKF Wiki freshness linter
│   └── templates/            #   PROJECT-README.md, WIKI-PAGE.md
├── _sessions/                # STATE: Live multi-window claim registry (never a wiki)
└── To Be Deleted/            # QUARANTINE: Reversible cloud-domain quarantine + MANIFEST.csv
```

### Zone B: Local-Only Runtime Root (`<local-runtime-root>/` — Never Cloud-Synced)
```text
<local-runtime-root>/         # e.g., C:\local-runtime\ or ~/local-runtime/
├── steno-active/             # Live session recordings/journals (archived to CONVERSATION_LOG on close)
├── scratch/                  # All disposable temp files, OCR dumps, test outputs, build caches
└── To Be Deleted/            # Reversible local-domain quarantine + MANIFEST.csv

<local-code-root>/            # e.g., ~/code/ — ONLY clean, active Git working copies
```

### Hard Boundary Rules
- **Factory vs. Product:** Stable rules, templates, and scripts (`_tools/`, `System/`) never mix with per-run drafts (`Projects/`, `Reports/`).
- **Projects vs. Wiki:** `Projects/<name>/` holds active work (tasks, `OPEN-ITEMS.md`, decisions). `Wiki/` holds compounding knowledge that outlives sprints and spans projects. Projects link to `Wiki/concepts/` — never duplicate.
- **Operational State vs. Knowledge:** `_sessions/` (live ownership) and `CONVERSATION_LOG/` (chronology) are never treated as Wiki pages.
- **Folder != Security Boundary:** Access control and sensitivity classification are separate from folder layout. Restricted/PII material stops in `Intake/needs-review/`.

---

## 4. Naming Conventions & File Lifecycle

Consistent filenames replace bespoke databases:
- **Folders:** `kebab-case` for repos/wiki/tools; `Title Case` for top-level human shelves (`Projects/`, `Reports/`).
- **Dated artifacts:** `YYYY-MM-DD-<topic>.md` or `<topic>-YYYYMMDD.md`.
- **Wiki pages:** lowercase `kebab-case.md` inside `Wiki/sources/` or `Wiki/concepts/`.
- **Log entries (`Wiki/log.md`):** `## [YYYY-MM-DD] <ingest|query|lint> | <Title>` (machine-parseable).
- **No empty placeholders:** Create a folder or doc only when real work populates it.
- **Reversible removal only:** Never hard-delete during agent work; move to domain-matched `To Be Deleted/<YYYYMMDD>-<run>/` with `MANIFEST.csv`.

---

## 5. Behavioral Core — Precedence, Tiers, Modes & DoD

### 5.1 Precedence Order (Highest Wins)
1. Safety, security, privacy, legal/compliance, and data-integrity constraints
2. Environment / organization rules
3. Per-project rules (`Projects/<name>/README.md`)
4. Workspace Operating Contract
5. Model defaults

### 5.2 Project Maturity Tiers (Default to Lowest Tier That Fits)
- **T0 (Script / Spike):** Single `README.md` (or none for throwaway).
- **T1 (Single-User Tool):** `README.md` + automated tests for changed behavior + end-of-task review.
- **T2 (Shared / Multi-User App):** Adds quality lens (security, a11y, perf, maintainability), reversible migrations, and decision records.
- **T3 (Critical / Enterprise):** Adds observability, rollback/deploy readiness, and strict exact-head gate receipts.

### 5.3 Operating Modes & Objective Escalation Triggers
- **Execute:** Routine, clearly requested work. Do it; summarize after.
- **Execute + Observe:** Do it; note adjacent issues at the end without stopping mid-task.
- **Clarify or Approve (Stop ONLY when a trigger fires):**
  1. Modifies authentication or authorization
  2. Performs a destructive or irreversible data/schema operation
  3. Changes a public API, contract, or shared interface
  4. Restructures a repo or affects multiple projects
  5. Creates a security/privacy exposure
  6. Conflicts with a stated requirement
  7. Has >= 2 valid interpretations with no safe default

### 5.4 Multi-Session & Multi-Agent Rules
- **Default to one model, different jobs:** Route via `AGENTS.md` before adding agents.
- **Spawn parallel workers only for:** independent parallel work, tasks that would bloat main context (e.g., large OCR/audit sweeps), or sustained monitoring.
- **Concurrency:** Each active session claims one lane in `_sessions/`; never raw-edit another session's claim.

---

## 6. Copy-Ready File Contracts

### 6.1 Root `AGENTS.md` (<60 Lines)
```markdown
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
```

### 6.2 `_tools/templates/PROJECT-README.md`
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
- **Read first:** `README.md`, `<canonical register>`
- **Skip by default:** `Archive/`, old receipts, raw transcripts
- **Code repo:** `<local-code-root>/<repo>`
- **Wiki links:** `../../Wiki/concepts/<relevant-concept>.md`
```

### 6.3 `_tools/templates/WIKI-PAGE.md` (OKF-Aligned)
```markdown
---
type: concept  # concept | source | entity | synthesis
status: draft  # draft | active | superseded
sources:
  - <relative path or URL to immutable raw source>
generated: YYYY-MM-DD
verified: false  # YYYY-MM-DD once human-verified
stale_after: YYYY-MM-DD
tags: []
---
# <Title>
## Summary
## Key Points
## Related Pages
```

### 6.4 Exempt Wiki Structural Files (`Wiki/index.md` & `Wiki/log.md`)
Both files use dedicated structural formats (from Karpathy's `llm-wiki.md`) and are explicitly exempt from OKF content-page frontmatter checks:
- **`Wiki/index.md`** (content catalog): Markdown bullet list of `[Title](relative/path.md) — 1-line summary`.
- **`Wiki/log.md`** (append-only chronological receipt log): Dated headings in the form `## [YYYY-MM-DD] <ingest|query|lint> | <Title>` followed by brief bullet receipts.

---

## 7. End-to-End Workflows (With Worked Example)

### Flow A: Knowledge Ingest (Worked Example: `arXiv:2603.16021v2`)
1. **Drop:** Owner drops `ICM__1_.tex` into `Intake/drop/arXiv-2603.16021v2/` (raw file stays immutable).
2. **Summarize:** Agent creates `Wiki/sources/icm-paper-arxiv-2603-16021v2.md` using `WIKI-PAGE.md` with OKF frontmatter (`verified: false`, `stale_after: +6 months`).
3. **Synthesize:** Agent updates or creates `Wiki/concepts/workspace-architecture-icm-wiki-okf.md` linking the new source.
4. **Catalog & Log:** Agent adds 1-line links to `Wiki/index.md` and appends `## [YYYY-MM-DD] ingest | ICM Paper` to `Wiki/log.md`.
5. **Human Check:** Owner reviews synthesis and flips `verified: YYYY-MM-DD`.

### Flow B: Fresh-Session Walk Test (Validation Gate)
Open a brand-new session with zero memory and ask three questions:
1. *"What is this workspace and what are its allowed top-level folders?"* -> Must answer from `AGENTS.md` alone.
2. *"Where do I work on Project X and what files should I read vs. skip?"* -> Must open only `Projects/X/README.md`.
3. *"What is our workspace health status right now?"* -> Must run `_tools/workspace_health.py` and report exact exit code and findings.

### Flow C: Deterministic Hygiene Check (`_tools/workspace_health.py`)
Run on demand or at session closeout:
- Checks every top-level entry against `ALLOWED_DIRS` (the 9 allowed folders) and `ALLOWED_FILES` -> flags any `UNLISTED_ROOT_DIR` or `UNLISTED_ROOT_FILE`.
- Scans `Wiki/**/*.md` (explicitly exempting `Wiki/index.md` and `Wiki/log.md` from content-page frontmatter checks) -> flags missing OKF keys (`type`, `status`, `sources` with at least one source path or URL, `generated`, `verified`, `stale_after`) or expired `stale_after` dates.
- Exits `0` if clean, `1` if any finding exists.

---

## 8. Anti-Patterns & Adoption Checklist

### What NOT To Do
- Do not pile 10+ `.md` files or scratch folders at the workspace root.
- Do not hand-edit a 30 KB `INDEX.md` or 500-line ASCII `SYSTEM.md`.
- Do not create empty placeholder folders "for later."
- Do not automate a workflow before running it manually 3–4 times.
- Do not treat prompts as hard security/safety enforcement — use hooks and scripts.

### 4-Phase Adoption Checklist
- [ ] **Phase 1 (Root & Map):** Quarantine root junk, lock the top-level allowlist (9 folders), create `<60-line` `AGENTS.md` + `WORKSPACE-IDEAS.md`.
- [ ] **Phase 2 (Templates & Pilot):** Add `PROJECT-README.md` + `WIKI-PAGE.md` under `_tools/templates/`; pilot on 1 active project.
- [ ] **Phase 3 (Wiki Loop):** Create `Wiki/` on your first real ingest (`index.md`, `log.md`, `sources/`, `concepts/`); run 3–4 manual ingests.
- [ ] **Phase 4 (Deterministic Linter):** Deploy `_tools/workspace_health.py` and pass the Fresh-Session Walk Test with `exit 0`.

---

## 9. Reference Bibliography & Concept Lineage

Every rule in this playbook traces to an explicit upstream source so maintainers know *why* a constraint exists before changing it:

1. **Interpretable Context Methodology (ICM) — Van Clief & McDermott (`arXiv:2603.16021v2`) & `RinDig/icm-architect`**
   - *Adopted concepts:* Folder structure as agent architecture; 10 architectural invariants; `<60-line` single-screen `AGENTS.md`; Factory vs. Product separation (`_tools/`, `System/` vs. `Projects/`, `Reports/`); Sequence / Shelf / Catalog folder roles; script-generated indexes (`INDEX.md`) over hand-edited catalogs; Fresh-Session Walk Test; 5-class workspace audit taxonomy (`catalog`, `contract`, `factory`, `product`, `dead`).
2. **CliefNotes (`Foundation`, `0.3 Walkthrough`, `Lesson 1.2`)**
   - *Adopted concepts:* `Map -> Rooms -> Tools` progression; start with the concrete job before adding folders; explicit **Read / Skip** routing tables capping context load to 2–3 files; manual 3–4x repetition rule before automating a workflow; single-model job routing before multi-agent orchestration; deterministic scripts and hooks as error-correction around probabilistic LLMs.
3. **Karpathy `llm-wiki.md` (Andrej Karpathy)**
   - *Adopted concepts:* 3-layer knowledge architecture (`Raw -> Wiki -> Schema`); 3 core operations (`Ingest`, `Query`, `Lint`); strict split between `Wiki/index.md` (content-oriented catalog) and `Wiki/log.md` (append-only chronological log); deferred `Wiki/` creation until first real ingest; keeping live operational state (`_sessions/`) and raw transcripts (`CONVERSATION_LOG/`) out of the Wiki.
4. **Open Knowledge Format (OKF)**
   - *Adopted concepts:* Vendor-neutral Markdown + YAML frontmatter for queryable provenance and freshness on every Wiki content page (`type`, `status`, `sources`, `generated`, `verified`, `stale_after`, optional `tags`), enforced deterministically by `_tools/workspace_health.py`.
5. **`PM-Workspace` Patterns**
   - *Adopted concepts:* Deterministic Python root-truth and status-lint automation (`_tools/workspace_health.py`); `WORKSPACE-IDEAS.md` systematization inbox for AI-proposed skills, rules, and fixes; minimal root surface area instead of 13+ root `.md` files or 500-line hand-maintained ASCII trees.
6. **[Engineering Operating Contract v1.1](Engineering-Operating-Contract-v1.1.md) & *The Pragmatic Programmer* (Andrew Hunt & David Thomas)**
   - *Adopted concepts:* 5-level precedence order; remove-before-add discipline; Maturity Tiers `T0–T3` with tier-scaled Definition of Done; 7 objective escalation triggers; DRY (single source of truth), orthogonality, reversibility (domain-matched `To Be Deleted/` quarantine + `MANIFEST.csv`), emergent artifacts, and friction-log pruning.
