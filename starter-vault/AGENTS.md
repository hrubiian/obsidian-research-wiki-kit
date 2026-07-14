# AGENTS.md — LLM-Wiki Schema

This file configures **any LLM coding agent** (Claude Code, OpenAI Codex, Google
Antigravity, Gemini CLI, Cursor, OpenCode/Pi, Aider, …) as the **disciplined
maintainer** of this wiki. It instantiates Andrej Karpathy's *LLM-wiki* pattern
([gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)),
extended with PDF-ingestion and bookshelf tooling from the
[Obsidian Research Wiki Kit](https://github.com/hrubiian/obsidian-research-wiki-kit).

> This is the **canonical** schema. `CLAUDE.md` and `GEMINI.md` in this vault just
> point here so agents that look for those filenames pick it up. If your agent
> reads none of these automatically, paste this file into its context / rules.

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
3. **The schema** (this file) — the conventions and workflows. Co-evolve it with
   the human as you discover what works for the domain.

## Directory structure

```
.
├── AGENTS.md            ← this schema (CLAUDE.md / GEMINI.md point here)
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

### Ingest a new source (PDF) — works with any agent
The kit's `wiki.py` CLI does the deterministic bookkeeping; your agent does the
reading and writing. From the vault root:

1. **Scaffold** draft notes (+ covers) from the PDFs in `Library/inbox/`:
   ```bash
   python3 wiki.py scaffold --emit /tmp/drafts.json
   ```
   Each draft has full bibliographic frontmatter, a page-1 cover, and body
   sections stubbed with `<!-- FILL -->`. It dedups by DOI, so it is safe to
   re-run after each drop.
2. **Fill each draft** listed in `/tmp/drafts.json`: read its PDF and write the
   `Abstract Overview` / `Key Findings` / relevance / `Related Pages` sections in
   the house style, set `tags`, flip `status: draft → complete`. Follow the exact
   task in `skills/ingest-pdf-reviews/references/fill_prompt.md` (agent-neutral).
   If your agent supports parallel subagents, dispatch one per draft; otherwise do
   them one at a time.
   - *Claude Code users:* the packaged `ingest-pdf-reviews` skill automates steps
     1–2 (say "ingest the new PDFs"). Other agents follow the steps above directly.
3. **Weave into the synthesis** — the part that makes this a wiki, not a folder of
   summaries: update the relevant `Synthesis/` pages (create one if a concept now
   deserves its own page), **flag contradictions** with existing claims, add/repair
   **cross-references**, then update `index.md` and append an `ingest` entry to
   `log.md`. A single source may touch 10–15 pages.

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

## Tooling notes
- `wiki.py` (poppler + stdlib) is fully agent-agnostic — any agent can shell out
  to it: `extract` (DOI→Crossref metadata), `apply` (merge into frontmatter),
  `scaffold` (draft notes + covers), `covers`.
- The Claude Code skills under `skills/` package the ingest workflow for a
  smoother trigger, but they are optional — this schema is self-contained.
