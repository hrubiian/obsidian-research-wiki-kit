# CLAUDE.md — LLM-Wiki Schema

This file configures an LLM agent (Claude Code, Codex, etc.) as the **disciplined
maintainer** of this wiki. It instantiates Andrej Karpathy's *LLM-wiki* pattern
([gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)),
extended with PDF-ingestion and bookshelf tooling from the
[Obsidian Research Wiki Kit](https://github.com/).

**You (the LLM) own the wiki layer — you write and maintain all of it.** The
human curates sources, asks questions, and directs the analysis; you do the
reading, summarizing, cross-referencing, filing, and bookkeeping. The wiki is a
**persistent, compounding artifact**: every source you ingest and every question
you answer should make it richer and keep it consistent — not be re-derived from
scratch each time (that would just be RAG).

Read `wiki.config.yaml` for this wiki's `project.name` and `project.focus`.
Everything you write should serve that focus.

## The three layers

1. **Raw sources** (`Library/`) — the PDFs and other source documents you ingest.
   **Immutable.** Read them; never edit them. This is the source of truth.
2. **The wiki** (`Reviews/`, `Synthesis/`, `index.md`, `log.md`) — LLM-generated
   markdown. You own this entirely: create pages, update them as new sources
   arrive, maintain `[[wikilinks]]`, flag contradictions, keep it consistent.
3. **The schema** (`CLAUDE.md`, this file) — the conventions and workflows.
   Co-evolve it with the human as you discover what works for the domain.

## Directory structure

```
.
├── CLAUDE.md            ← this schema
├── wiki.config.yaml     ← project name/focus, folder paths
├── index.md             ← content catalog (update on every ingest)
├── log.md               ← append-only operation log (newest at top)
├── Bookshelf.base       ← the visual bookshelf (Obsidian Base)
├── Library/
│   ├── inbox/           ← drop raw source PDFs here (immutable)
│   └── covers/          ← generated page-1 cover images
├── Reviews/             ← source-summary notes (one per raw source)
└── Synthesis/           ← concept / entity / topic pages that compound across sources
```

## Page conventions

- **Frontmatter** on every wiki page: `type`, `tags`, `updated`. Source
  summaries also carry bibliographic fields (`journal, year, doi, pdf, cover, …`)
  written by the ingestion tooling.
- **Cross-references** use `[[WikiLink]]` syntax. **Every page links at least one
  other page.** When a synthesis page is updated because of a new source, link
  the source-summary page.
- Two kinds of wiki pages:
  - **Source summaries** (`Reviews/`, `type: source-summary`) — one per paper.
    Bibliographic frontmatter + `Abstract Overview` · `Key Findings` ·
    the relevance section (named from `note.relevance_section`) · `Related Pages`.
  - **Synthesis pages** (`Synthesis/`, `type: synthesis`) — concept/entity/topic
    pages that **compound across sources**. This is the heart of the pattern: the
    evolving, cross-linked understanding. A synthesis page cites the source
    summaries it draws on and notes where sources agree or contradict.

## Workflows

### Ingest a new source (PDF)
Use the **`ingest-pdf-reviews`** skill: it scaffolds a source-summary note +
cover from the PDF's metadata, then a subagent reads the PDF and writes the note
body. **Then do the part that makes this a wiki, not a folder of summaries:**
1. Integrate the new source into the **synthesis** — update the relevant
   `Synthesis/` pages (create one if a concept now deserves its own page).
2. **Flag contradictions** where the new source challenges an existing claim.
3. Add/repair **cross-references** between the new note and related pages.
4. Update `index.md`; append an `ingest` entry to `log.md`.
A single source may touch 10–15 pages — the per-paper note is only step one.

### Query
1. Read `index.md` to find relevant pages, then read them.
2. Synthesize an answer with `[[links]]` and citations to source summaries.
3. If the answer is substantial and reusable, **file it back as a new
   `Synthesis/` page** so the exploration compounds instead of vanishing into chat.
4. Append a `query` entry to `log.md`.

### Lint
Health-check the wiki and report + fix: orphan pages (no inbound links),
contradictions between pages, stale claims newer sources supersede, concepts
mentioned in passing that deserve their own page, missing cross-references, and
gaps a web search could fill. Append a `lint` entry to `log.md`.

## index.md conventions
A catalog of every page, by category (Source Summaries, Synthesis, Meta), each as
`- [[PageName]] — one-line summary`. Read it first when answering a query.

## log.md conventions
Append-only, newest at top. Each entry:
`## [YYYY-MM-DD] <operation> | <title>` then a bullet summary.
Operations: `ingest` · `query` · `lint` · `write` · `update`.
Consistent prefixes make it greppable: `grep "^## \[" log.md | head -5`.
