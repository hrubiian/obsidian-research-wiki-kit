# Obsidian Research Wiki Kit

[![CI](https://github.com/hrubiian/obsidian-research-wiki-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/hrubiian/obsidian-research-wiki-kit/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

A research-literature instantiation of **[Andrej Karpathy's LLM-wiki pattern](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)** —
an LLM that *builds and maintains* a persistent, cross-linked knowledge wiki for
you — extended with PDF ingestion, automatic metadata, and a visual bookshelf.

Instead of RAG (retrieve chunks, answer, forget), the LLM reads each source and
**integrates it into a compounding synthesis**: per-paper notes *and* concept
pages that cross-reference each other, flag contradictions, and stay current as
you add sources. You curate and ask questions; the LLM does the reading,
summarizing, cross-referencing, and bookkeeping.

This kit adds the parts the abstract pattern leaves to you: drop a PDF and get a
note with clean bibliographic frontmatter (from [Crossref](https://www.crossref.org/)),
a first-page **cover thumbnail**, and an AI-written summary — all surfaced as a
sortable, filterable **bookshelf** ([Obsidian Bases](https://help.obsidian.md/bases)) —
for **any** field. New to the pattern? Read [`docs/the-llm-wiki-pattern.md`](docs/the-llm-wiki-pattern.md).

![The 📕 PDF shelf — an Obsidian Bases card view of source-summary notes, each showing the paper's first-page cover, year, journal, PDF link, and tags.](screenshots/pdf-shelf.png)

## What's in the box

| Piece | What it does |
|---|---|
| **`starter-vault/AGENTS.md`** | The **schema** — configures your LLM agent as a disciplined wiki maintainer (three-layer architecture + ingest/query/lint workflows + synthesis-page conventions). The cross-agent standard; `CLAUDE.md`/`GEMINI.md` point to it. This is the heart of the LLM-wiki pattern. |
| **`wiki.py`** | Single-file, **stdlib-only** CLI, agent-agnostic: `init` a vault, `extract` metadata (DOI→Crossref + OpenAlex topics/OA/citations), `apply` it to notes, `scaffold` draft notes, render `covers`. |
| **`skills/`** | Two [Claude Code](https://claude.com/claude-code) skills — `pdf-metadata-to-json` and `ingest-pdf-reviews` — that package the ingestion workflow for a one-line trigger. Optional; other agents follow `AGENTS.md` directly. |
| **`starter-vault/`** | A ready-to-open Obsidian vault: `AGENTS.md` schema (+ `CLAUDE.md`/`GEMINI.md` pointers), `Reviews/` (source summaries) + `Synthesis/` (concept pages), `index.md`/`log.md`, Bases enabled, and `Bookshelf.base` (10 views incl. the 📕 PDF shelf). |
| **`wiki.config.yaml`** | One file for everything topic-specific (project name, focus, folders). |

## Requirements

- **Python 3.9+** — no `pip install` needed.
- **[poppler-utils](https://poppler.freedesktop.org/)** — provides `pdfinfo`,
  `pdftotext`, `pdftoppm`. (`apt install poppler-utils` / `brew install poppler`.)
- Internet access to `api.crossref.org` (the tool degrades gracefully offline).
- *Optional:* Claude Code, Codex, Antigravity to use the AI ingestion skills.

## Quickstart

```bash
git clone https://github.com/hrubiian/obsidian-research-wiki-kit && cd obsidian-research-wiki-kit

# 1. Scaffold a new vault (copies the starter template + the CLI into it)
python3 wiki.py init ~/my-wiki
cd ~/my-wiki

# 2. Tell it your topic
$EDITOR wiki.config.yaml         # set project.name and project.focus

# 3. Drop PDFs into Library/inbox/, then scaffold notes (+ covers)
python3 wiki.py scaffold

# 4. Open ~/my-wiki in Obsidian → open Bookshelf.base → 📕 PDF shelf
```

Each scaffolded note has full frontmatter, a cover, and body sections stubbed
with `<!-- FILL -->`. Fill them by hand, or let your LLM agent do it (next section).

## AI ingestion (with any agent)

Point your coding agent — **Claude Code, OpenAI Codex, Google Antigravity, Gemini
CLI, Cursor, …** — at the vault. Its schema lives in `AGENTS.md` (the cross-agent
standard; `CLAUDE.md`/`GEMINI.md` point to it), so the agent already knows the
ingest / query / lint workflows. Say *"ingest the new PDFs"* and it will scaffold
the notes, read each PDF, write the summary in your house style, weave it into the
`Synthesis/` pages, and update `index.md`/`log.md`.

**Claude Code** gets a smoother trigger via the packaged skills:
```bash
./install.sh                     # copies the two skills into ~/.claude/skills
```
Other agents need no install — they follow `AGENTS.md` directly (and can shell out
to `wiki.py`). See [`docs/how-it-works.md`](docs/how-it-works.md).

> **Honesty note.** Claude Code is the reference implementation (developed and used
> end-to-end). Other agents are supported *by design* — they read the same
> `AGENTS.md` and the same `wiki.py` — but each one's exact behavior hasn't been
> exhaustively tested. If your agent does something odd, the schema is plain
> markdown you can adjust. Likewise, the Obsidian **Bases** views assume a recent
> Obsidian (1.9+); if a filtered view (e.g. the 📕 PDF shelf) shows empty, tweak the
> filter in the Bases UI — the syntax has shifted across Obsidian versions.

## CLI reference

```bash
python3 wiki.py init     <new-vault-dir>
python3 wiki.py extract  <pdf|dir> [--out meta.json] [--no-crossref]
python3 wiki.py apply    <meta.json> [--dry-run] [--overwrite] [--fields a,b,c]
python3 wiki.py scaffold [<pdf|dir>] [--dry-run] [--emit drafts.json] [--no-cover]
python3 wiki.py covers   [<pdf|dir>]
```
Paths default to `wiki.config.yaml`; flags override. Full docs in [`docs/`](docs/).

## Docs
- [The LLM-wiki pattern](docs/the-llm-wiki-pattern.md) (start here) ·
  [Quickstart](docs/quickstart.md) · [Configuration](docs/configuration.md) ·
  [How it works](docs/how-it-works.md) · [Customizing for your topic](docs/customizing-for-your-topic.md)

## Credits & prior art

The **LLM-wiki pattern** is [Andrej Karpathy's](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) —
this repo is one concrete, research-focused instantiation of it (his file is not
bundled here; read it at the link). Other instantiations worth a look:
[NicholasSpisak/second-brain](https://github.com/NicholasSpisak/second-brain)
(generic "second brain") and various community guides. This kit's niche is the
research-literature specialization: PDF metadata, cover thumbnails, and the Bases
bookshelf. Adjacent tools that solve *pieces* of this differently include the
Obsidian [Zotero Integration](https://github.com/mgmeyers/obsidian-zotero-integration)
and [obsidian-bookshelf](https://github.com/dsebastien/obsidian-bookshelf) plugins.

## Contact
nazariihrubiian@gmail.com

## License
MIT — see [LICENSE](LICENSE). Contributions welcome.

---
*Karpathy's LLM-wiki pattern, specialized for research literature — so anyone can
build a compounding, browsable knowledge wiki for their own field.*
