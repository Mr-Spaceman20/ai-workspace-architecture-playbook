<p align="center">
  <img src="../assets/banner.svg" alt="AI Workspace Architecture &amp; Operating Playbook v1.1.0 — Workspace Templates" width="100%" />
</p>

<p align="center"><em>Copy-ready starter templates for the <a href="../AI-Workspace-Architecture-Playbook-v1.md">AI Workspace Architecture &amp; Operating Playbook v1.1.0</a>.</em></p>

# Workspace Templates

Copy these files into your own workspace (this repository is the playbook source, not a workspace).

| Template | Destination in Your Workspace | Purpose |
|---|---|---|
| `AGENTS.md` | `<workspace-root>/AGENTS.md` | `<60-line` root routing map listing the 9 allowed top-level folders |
| `PROJECT-README.md` | `<workspace-root>/Projects/<Project>/README.md` | Project front door with tier metadata, Read/Skip routing, filing rules, and child projects |
| `PROJECT-INDEX.md` | `<workspace-root>/Projects/<Project>/INDEX.md` | Map of actual project folders, files, and declared child projects |
| `WIKI-PAGE.md` | `<workspace-root>/Wiki/sources/<slug>.md` or `Wiki/concepts/<slug>.md` | OKF-compliant Wiki content page (replace placeholder dates/sources) |
| `WIKI-INDEX.md` | `<workspace-root>/Wiki/index.md` | Exempt content catalog (`[Title](path) — 1-line summary`) |
| `WIKI-LOG.md` | `<workspace-root>/Wiki/log.md` | Exempt append-only chronological log (`ingest` / `query` / `lint`) |
