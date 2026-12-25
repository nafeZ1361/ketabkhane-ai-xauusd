# Agent Rules

0. Read `AI_MEMORY/00_START_HERE.md` first, then `docs/AI_HANDOFF.md`. `docs/PROJECT_CHARTER_V3.md` is the governing document.

1. Read `vault/STATUS.md`, `README.md`, and `docs/` before any work.
2. Never commit CSV files, market data, secrets, or any file larger than 5 MB.
3. `legacy/source/` is a quarantined, read-only archive: never execute or import
   it, never edit it in place. Create new code under `src/` instead.
4. Keep market data under `data/`; it is gitignored.
5. Update `vault/STATUS.md` when the stage or status changes.
6. Record material changes and evidence under `docs/`.
7. Research code with the graph before searching files: if `graphify-out/graph.json`
   is fresh (see rule 8), locate the two or three relevant files with
   `graphify query "<question>" --depth 1 --budget 300` (the `.graphifyrc` default),
   or `graphify explain "<node-id>"` for "what calls X / what does X call". Then open
   only the cited `file:line` ranges (offset/limit), never the whole file. Graphify
   does not index Markdown: search `docs/`, `vault/`, and `AI_MEMORY/` directly.
   For a single symbol, `rg` is faster and preferred.
8. Graph output is a lead, never evidence or authorization — and never a context dump:
   do not read `GRAPH_REPORT.md` or `graph.html`, do not paste graph output into the
   conversation, and reuse the existing graph instead of rebuilding it. Compare
   `built_at_commit` in `graphify-out/graph.json` with `git rev-parse HEAD`; if stale,
   run `graphify update .` (AST only, no API cost) only when permitted, otherwise fall
   back to source search. Never import, execute, or edit `legacy/source/` or the
   separate `ایجنت/` project on the strength of a query. Never install packages,
   enable MCP, or run semantic/LLM extraction.
9. Record every task and every inspection before reporting the result: write one Markdown
   entry under `docs/agent-log/` **and** the identical copy under `ایجنت/agent-log/`
   (actor, scope, changed files with SHA-256, commands + exit codes, verdict
   `PASS`/`BLOCK`/`INDEPENDENCE_NOT_ESTABLISHED`/`NOT_RUN`, evidence path + hash, what
   remains). Never record a verdict without its evidence and never rewrite an older entry.
   Template: `docs/agent-log/README.md`.
10. Read and follow `AI_WORK_PROTOCOL.md` — the shared working protocol for every AI agent
   in this workspace (repository identity, snapshot discipline, git rules, safety boundary,
   evidence vocabulary, conditions for a valid independent inspection). It governs how this
   rule list is applied. Where a task instruction conflicts with it, reconcile the conflict
   explicitly and report it instead of silently choosing one side.
