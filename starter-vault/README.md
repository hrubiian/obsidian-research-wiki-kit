# Starter vault

Open **this folder** as a vault in Obsidian (Open folder as vault). It ships with:

- `Bookshelf.base` — the visual bookshelf (needs the core **Bases** plugin, Obsidian 1.9+).
- `.obsidian/` — Bases enabled and note property types pre-registered.
- `Reviews/` — where source-summary notes live (one example note to delete).
- `Library/inbox/` — drop new PDFs here; `Library/covers/` — generated cover images.
- `wiki.config.yaml` — edit `project.name` and `project.focus` for your topic.
- `index.md`, `log.md` — catalog and operation log.

## First ingest

From this folder (with `wiki.py` one level up, or copy it in):

```bash
python3 ../wiki.py scaffold          # draft notes + covers for PDFs in Library/inbox/
```

Then fill each note's body — by hand, or with the `ingest-pdf-reviews` Claude Code
skill (see the kit's top-level README). Finally, browse `Bookshelf.base`.
