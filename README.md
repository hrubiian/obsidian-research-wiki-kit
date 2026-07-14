# Obsidian Research Wiki Kit

A research-literature instantiation of **[Andrej Karpathy's LLM-wiki pattern](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)** —
an LLM that *builds and maintains* a persistent, cross-linked knowledge wiki for
you — extended with PDF ingestion, automatic metadata, and a visual bookshelf.

Instead of RAG (retrieve chunks, answer, forget), the LLM reads each source and
**integrates it into a compounding synthesis**: per-paper notes *and* concept
pages that cross-reference each other, flag contradictions, and stay current as
you add sources. You curate and ask questions; the LLM does the reading,
summarizing, cross-referencing, and bookkeeping.

> "Obsidian is the IDE; the LLM is the programmer; the wiki is the codebase." — Karpathy

This kit adds the parts the abstract pattern leaves to you: drop a PDF and get a
note with clean bibliographic frontmatter (from [Crossref](https://www.crossref.org/)),
a first-page **cover thumbnail**, and an AI-written summary — all surfaced as a
sortable, filterable **bookshelf** ([Obsidian Bases](https://help.obsidian.md/bases)) —
for **any** field. New to the pattern? Read [`docs/the-llm-wiki-pattern.md`](docs/the-llm-wiki-pattern.md).

![the PDF shelf: a wall of first-page cover thumbnails]  <!-- add a screenshot here -->

## What's in the box

| Piece | What it does |
|---|---|
| **`starter-vault/CLAUDE.md`** | The **schema** — configures the LLM as a disciplined wiki maintainer (three-layer architecture + ingest/query/lint workflows + synthesis-page conventions). This is the heart of the LLM-wiki pattern. |
| **`wiki.py`** | Single-file, **stdlib-only** CLI: `extract` metadata (DOI→Crossref), `apply` it to notes, `scaffold` draft notes, render `covers`. |
| **`skills/`** | Two [Claude Code](https://claude.com/claude-code) skills — `pdf-metadata-to-json` and `ingest-pdf-reviews` — for AI-driven, end-to-end ingestion (scaffold → read the PDF → write the summary → weave into the synthesis). |
| **`starter-vault/`** | A ready-to-open Obsidian vault: `CLAUDE.md` schema, `Reviews/` (source summaries) + `Synthesis/` (concept pages), `index.md`/`log.md`, Bases enabled, and `Bookshelf.base` (10 views incl. the 📕 PDF shelf). |
| **`wiki.config.yaml`** | One file for everything topic-specific (project name, focus, folders). |

## Requirements

- **Python 3.9+** — no `pip install` needed.
- **[poppler-utils](https://poppler.freedesktop.org/)** — provides `pdfinfo`,
  `pdftotext`, `pdftoppm`. (`apt install poppler-utils` / `brew install poppler`.)
- Internet access to `api.crossref.org` (the tool degrades gracefully offline).
- *Optional:* Claude Code, to use the AI ingestion skills.

## Quickstart

```bash
git clone <this-repo> research-wiki-kit && cd research-wiki-kit

# 1. Make your vault from the starter and add the CLI
cp -r starter-vault ~/my-wiki && cp wiki.py ~/my-wiki/
cd ~/my-wiki

# 2. Tell it your topic
$EDITOR wiki.config.yaml         # set project.name and project.focus

# 3. Drop PDFs into Library/inbox/, then scaffold notes (+ covers)
python3 wiki.py scaffold

# 4. Open ~/my-wiki in Obsidian → open Bookshelf.base → 📕 PDF shelf
```

Each scaffolded note has full frontmatter, a cover, and body sections stubbed
with `<!-- FILL -->`. Fill them by hand, or let Claude Code do it (next section).

## AI ingestion (optional, with Claude Code)

```bash
./install.sh                     # copies the two skills into ~/.claude/skills
```

Then, from your vault: *"ingest the new PDFs"* triggers the `ingest-pdf-reviews`
skill, which scaffolds the notes and dispatches a subagent per paper to read the
PDF and write the summary in your wiki's house style, then updates `index.md`
and `log.md`. See [`docs/how-it-works.md`](docs/how-it-works.md).

## CLI reference

```bash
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

## License
MIT — see [LICENSE](LICENSE). Contributions welcome.

---
*Karpathy's LLM-wiki pattern, specialized for research literature — so anyone can
build a compounding, browsable knowledge wiki for their own field.*
