---
name: ingest-pdf-reviews
description: >-
  Automate turning newly added PDFs into source-summary notes in a research
  wiki: scaffold a note per new PDF (frontmatter + cover from metadata) and then
  dispatch a subagent per note to write the body in the wiki's house style, then
  update index.md and log.md. Use whenever the user drops new PDFs into the
  library and wants notes created/ingested, asks to "process/ingest the new
  PDFs", batch-create summaries for a set of papers, or wants agents to fill in
  review content from PDFs. Builds on the pdf-metadata-to-json skill / wiki.py.
  NOT for editing one existing note by hand, and NOT for mass-importing an
  entire multi-topic reference library (see the relevance guardrail).
---

# Ingest new PDFs into notes (scaffold + agent-fill)

Part of the **Obsidian Research Wiki Kit**: **new PDF → drafted note (metadata +
cover) → subagent writes the body → wiki updated**. Scaffolding is deterministic
(a script); writing an accurate, cross-linked summary needs a model that has
read the paper (a subagent). Read `wiki.config.yaml` for the project name/focus
and folder paths.

## Relevance guardrail (read first)
If the PDF library mirrors a **multi-topic reference manager** (e.g. Zotero), it
may contain papers unrelated to this wiki. Do **not** scaffold from the whole
library. Scaffold from `config paths.intake` — the curated drop zone. If asked
to pull from a broader library, run `extract` first and **present the candidate
list for the user to choose** (dedup by DOI, skip supplemental files).

## Workflow

### 1 — Scaffold draft notes (deterministic)
```bash
python3 wiki.py scaffold --emit /tmp/drafts.json     # uses config paths.intake/reviews/covers
python3 wiki.py scaffold --dry-run                   # preview first
```
Creates one draft note per **not-yet-reviewed** PDF (dedup by DOI and existing
PDF links) with frontmatter, a `## Metadata` block, a page-1 `cover:`, and body
sections stubbed with `<!-- FILL -->`. `--emit` lists the drafts for step 2.
If it reports "0 drafts", stop — nothing new.

### 2 — Fill the bodies with subagents
Read `references/fill_prompt.md`. For **each** draft in the emitted JSON,
dispatch one subagent with that prompt, substituting the note/PDF paths and the
`{{PROJECT_NAME}}` / `{{PROJECT_FOCUS}}` tokens from `wiki.config.yaml`. Launch
them in parallel (independent tasks). For large batches, go in waves of 4-6 and
check the first wave before continuing.

### 3 — Finalize the wiki
1. Spot-check a couple of filled notes for accuracy and `status: complete`.
2. Add rows to `index.md` and bump any counts.
3. Append an `ingest` entry to `log.md`.

## Files
- `references/fill_prompt.md` — the subagent task template + finalize checklist.
- Engine: the kit's `wiki.py` (`scaffold` subcommand).

## Draft tracking
`status: draft` marks a note whose body still needs filling. Find stragglers:
```bash
grep -rl '^status: draft' Reviews/
```
The starter Base already has a **🚧 Drafts** view (`note.status == "draft"`).
