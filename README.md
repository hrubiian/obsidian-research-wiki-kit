# Obsidian Research Wiki Kit

Turn a folder of PDFs into a metadata-rich, cross-linked, **visually browsable**
research literature wiki in [Obsidian](https://obsidian.md) — for **any** field.

Drop PDFs → get one note per paper with clean bibliographic frontmatter (from
[Crossref](https://www.crossref.org/)), a first-page cover thumbnail, and an
AI-written summary — all surfaced as a sortable, filterable **bookshelf**
powered by Obsidian [Bases](https://help.obsidian.md/bases).

![the PDF shelf: a wall of first-page cover thumbnails]  <!-- add a screenshot here -->

## Why

Reference managers store PDFs; they don't help you *think* across papers. This
kit builds a wiki where every paper is a linkable note with structured metadata
and a written "why this matters to me" section, and where a Base view turns the
whole collection into a cover-image bookshelf you can sort by year, journal,
publisher, article type, or open-access status.

## What's in the box

| Piece | What it does |
|---|---|
| **`wiki.py`** | Single-file, **stdlib-only** CLI: `extract` metadata, `apply` it to notes, `scaffold` draft notes, render `covers`. |
| **`skills/`** | Two [Claude Code](https://claude.com/claude-code) skills — `pdf-metadata-to-json` and `ingest-pdf-reviews` — for AI-driven, end-to-end ingestion. Optional. |
| **`starter-vault/`** | A ready-to-open Obsidian vault: Bases enabled, property types seeded, the `Bookshelf.base` (10 views incl. the 📕 PDF shelf), and an example note. |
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
- [Quickstart](docs/quickstart.md) · [Configuration](docs/configuration.md) ·
  [How it works](docs/how-it-works.md) · [Customizing for your topic](docs/customizing-for-your-topic.md)

## License
MIT — see [LICENSE](LICENSE). Contributions welcome.

---
*Built from a real ErCas12a / nuclear-transport wiki, generalized so anyone can
build the same for their own field.*
