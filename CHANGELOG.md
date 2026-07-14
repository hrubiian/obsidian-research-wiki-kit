# Changelog

## [0.1.0] — 2026-07-14
Initial release.
- `wiki.py` single-file CLI: `extract` (DOI → Crossref metadata), `apply`
  (merge into note frontmatter), `scaffold` (draft notes + page-1 covers),
  `covers`. Standard-library only; poppler is the only binary dependency.
- `wiki.config.yaml` for all topic-specific settings (project name/focus, folder
  paths, Crossref mailto, cover width).
- Claude Code skills `pdf-metadata-to-json` and `ingest-pdf-reviews` for
  AI-driven end-to-end ingestion, with a relevance guardrail against
  multi-topic reference libraries.
- Starter Obsidian vault: Bases enabled, property types seeded, `Bookshelf.base`
  with 10 views including a cover-image **📕 PDF shelf**, and an example note.
- Docs: quickstart, configuration, how-it-works, customizing-for-your-topic.
