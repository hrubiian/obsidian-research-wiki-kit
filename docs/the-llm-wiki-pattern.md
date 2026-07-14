# The LLM-wiki pattern

This kit is an instantiation of **Andrej Karpathy's LLM-wiki pattern**. If you
only read one thing, read the original — it's short and it's the whole idea:

> **Andrej Karpathy, "LLM Wiki"** —
> <https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f>

Everything below is a summary in our own words, plus how this kit extends it.
Credit for the pattern is entirely Karpathy's; this repo is one concrete
research-focused implementation of it.

## The core idea (in brief)

Most LLM-over-documents setups are **RAG**: you upload files, the model retrieves
chunks at query time, answers, and forgets. Knowledge is re-derived on every
question; nothing accumulates.

The LLM-wiki flips this. The LLM **incrementally builds and maintains a
persistent, interlinked markdown wiki** that sits between you and the raw
sources. Ingesting a source doesn't just index it — the LLM reads it, extracts
what matters, and *integrates* it: updating concept pages, revising summaries,
flagging contradictions, strengthening the synthesis. The wiki is a **compounding
artifact** — the cross-references are already there, the contradictions already
flagged, the synthesis already reflects everything you've read.

> "Obsidian is the IDE; the LLM is the programmer; the wiki is the codebase."
> — Karpathy

You curate sources and ask good questions; the LLM does the reading,
summarizing, cross-referencing, and bookkeeping that makes a knowledge base
actually stay useful. It's Vannevar Bush's **Memex** (1945) with the one part he
couldn't solve — who does the maintenance — handled by the LLM.

## The three layers
- **Raw sources** — immutable source documents (`Library/`). The LLM reads, never edits.
- **The wiki** — LLM-generated markdown (`Reviews/`, `Synthesis/`, `index.md`, `log.md`).
- **The schema** — `AGENTS.md`, the config that makes the LLM a disciplined
  maintainer rather than a generic chatbot. Co-evolved with you over time.

## Operations
- **Ingest** — drop a source, the LLM summarizes it *and* weaves it into the synthesis.
- **Query** — ask questions; good answers get filed back as new pages so they compound.
- **Lint** — periodic health-check for orphans, contradictions, stale claims, gaps.

`index.md` (content catalog) and `log.md` (chronological, greppable) let the LLM
navigate the wiki as it grows — no embedding/RAG infrastructure needed at the
~hundreds-of-pages scale.

## How this kit extends the pattern

Karpathy's file is deliberately abstract ("share it with your agent and
instantiate a version that fits your needs"). This kit is a batteries-included
instantiation specialized for **research literature**:

| Pattern element | What the kit adds |
|---|---|
| Raw sources | **`wiki.py`** auto-derives bibliographic metadata from each PDF (DOI → Crossref) and renders a **page-1 cover** — no manual data entry. |
| Ingest workflow | The **ingest workflow** (in `AGENTS.md`; packaged as a Claude Code skill) scaffolds a source-summary note + cover, then the agent reads the PDF and writes the body in your house style — including "read it inside." |
| Navigating the wiki | `index.md`/`log.md` per the pattern, **plus** an Obsidian **Bases bookshelf** (`Bookshelf.base`) that turns source summaries into a sortable, filterable, cover-image shelf. |
| The schema | A ready-made generalized **`AGENTS.md`** with the ingest/query/lint workflows and synthesis-page conventions. |

The result: the compounding synthesis of the LLM-wiki pattern, made friendly to
PDF sources and browsable at a glance — for any research field.

## Other implementations
The pattern has several instantiations worth looking at — e.g.
[NicholasSpisak/second-brain](https://github.com/NicholasSpisak/second-brain)
(generic "second brain") and various community guides. This kit's niche is the
research-literature specialization (PDF metadata, covers, bookshelf).
