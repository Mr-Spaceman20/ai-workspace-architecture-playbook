# Workspace Templates

Copy these files into your own workspace (this repository is the playbook source, not a workspace).

| Template | Destination in Your Workspace | Purpose |
|---|---|---|
| `AGENTS.md` | `<workspace-root>/AGENTS.md` | `<60-line` root routing map listing the 9 allowed top-level folders |
| `PROJECT-README.md` | `<workspace-root>/Projects/<Project>/README.md` | Project front door with tier metadata and Read/Skip routing |
| `WIKI-PAGE.md` | `<workspace-root>/Wiki/sources/<slug>.md` or `Wiki/concepts/<slug>.md` | OKF-compliant Wiki content page (replace placeholder dates/sources) |
| `WIKI-INDEX.md` | `<workspace-root>/Wiki/index.md` | Exempt content catalog (`[Title](path) — 1-line summary`) |
| `WIKI-LOG.md` | `<workspace-root>/Wiki/log.md` | Exempt append-only chronological log (`ingest` / `query` / `lint`) |
