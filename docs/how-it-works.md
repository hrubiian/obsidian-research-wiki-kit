# How it works

## The pipeline

```
PDF in Library/inbox/
      │
      ▼   wiki.py scaffold  (deterministic)
   ┌──────────────────────────────────────────────┐
   │ 1. pdfinfo/pdftotext → find DOI               │
   │    (first pages → last page → whole document) │
   │ 2. DOI → Crossref → journal, authors, year,   │
   │    volume, publisher, type, ISSN              │
   │ 3. DOI → OpenAlex → field, topics, OA status, │
   │    citation count                             │
   │ 4. pdftoppm → page-1 cover PNG                 │
   │ 5. write Reviews/<Author_Year_Keywords>.md    │
   │    (frontmatter + Metadata + cover + stubs)   │
   └──────────────────────────────────────────────┘
      │
      ▼   your LLM agent  (per-note; parallel if it supports subagents)
   ┌──────────────────────────────────────────────┐
   │ read the PDF → write Abstract / Key Findings /│
   │ Relevance / Related Pages in the house style, │
   │ set tags, flip status: draft → complete       │
   └──────────────────────────────────────────────┘
      │
      ▼   the LLM (per AGENTS.md) — this is the LLM-wiki part
   ┌──────────────────────────────────────────────┐
   │ weave the source into the SYNTHESIS: update   │
   │ Synthesis/ concept pages, flag contradictions,│
   │ add cross-references, update index.md + log.md│
   └──────────────────────────────────────────────┘
      │
      ▼
   Bookshelf.base  →  sortable, filterable, cover-image shelf
```

The per-paper note is only step one. What makes this a **wiki** and not a folder
of summaries is the last step: the LLM integrates each source into the compounding
`Synthesis/` pages, per the workflows in `AGENTS.md`. See
[the LLM-wiki pattern](the-llm-wiki-pattern.md).

## Why the split
Scaffolding is bookkeeping — a script does it deterministically and cheaply, and
it is safe to re-run (it dedups by DOI and by existing PDF links, so re-running
after each new drop only processes what's new). Writing an accurate, well
cross-linked summary needs a model that has actually read the paper — a subagent.
Keeping them separate makes each cheap to re-run independently.

## Why DOI → Crossref (+ OpenAlex)
Publisher PDFs expose wildly inconsistent embedded metadata (often just the
typesetter in `Producer`, a wrong/empty title, no journal). A paper's **DOI** is
a stable global key that [Crossref](https://api.crossref.org) resolves to clean,
canonical fields. So the strategy is: find the DOI *anywhere* in the file, then
let Crossref supply the metadata. Embedded metadata is only the offline fallback.

Crossref, however, stopped populating subject/field. So the same DOI is also sent
to [OpenAlex](https://openalex.org) (free, no key) for **topics/`field`**, a
reliable **open-access** status, and an up-to-date **citation count**. Crossref
owns the bibliographic fields; OpenAlex only fills those gaps. Disable with
`--no-openalex`.

## The bookshelf (Obsidian Bases)
`Bookshelf.base` reads every note's frontmatter and renders views:
tables (by year, journal, publisher, article type, open-access, A–Z, drafts) and
**cards** (`🗂 Bookshelf`, `📕 PDF shelf`) that use the `cover` property as the
card image — a wall of first-page thumbnails. Adding a new frontmatter field +
registering its type in `.obsidian/types.json` is all it takes to add a new
filter column (see `skills/pdf-metadata-to-json/references/base_and_types.md`).

## Relevance guardrail
If your PDF library mirrors a multi-topic reference manager, `scaffold` works off
the curated `paths.intake` folder, not the whole library — so unrelated papers
never become notes. Pulling from a broader library asks you to choose first.
