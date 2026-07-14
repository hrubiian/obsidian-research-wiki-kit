# Starter vault

Open **this folder** as a vault in Obsidian (Open folder as vault). It's a ready
instantiation of the [LLM-wiki pattern](../docs/the-llm-wiki-pattern.md). It ships with:

- `AGENTS.md` — **the schema**: configures your LLM agent as the wiki's maintainer
  (three layers + ingest/query/lint workflows). Works with Claude Code, Codex,
  Antigravity, Gemini CLI, etc.; `CLAUDE.md`/`GEMINI.md` point to it.
- `Reviews/` — source-summary notes (one per paper); `Synthesis/` — concept pages
  that compound across sources. One example in each to delete.
- `Library/inbox/` — drop new PDFs here; `Library/covers/` — generated cover images.
- `Bookshelf.base` — the visual bookshelf (needs the core **Bases** plugin, Obsidian 1.9+).
- `.obsidian/` — Bases enabled and note property types pre-registered.
- `wiki.config.yaml` — edit `project.name` and `project.focus` for your topic.
- `index.md`, `log.md` — content catalog and operation log.

## First ingest

From this folder (with `wiki.py` one level up, or copy it in):

```bash
python3 ../wiki.py scaffold          # draft notes + covers for PDFs in Library/inbox/
```

Then fill each note's body — by hand, or by pointing your LLM agent at this vault
(it reads `AGENTS.md`) and saying "ingest the new PDFs". Finally, browse
`Bookshelf.base`.
