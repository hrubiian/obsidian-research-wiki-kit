# Changelog

## [0.4.0] — 2026-07-15
Reliability & onboarding (Tier 1).
- **`wiki init <path>`** — scaffold a new vault (starter template + CLI) in one
  command; replaces the manual `cp -r starter-vault && cp wiki.py` step.
- **Tests + CI** — a `pytest` suite (17 tests: config parsing, DOI handling,
  slug/YAML, Crossref normalization, no-clobber/dry-run frontmatter merge,
  scaffold templating) and a GitHub Actions workflow (Python 3.9–3.13, ruff, an
  `init` smoke test, and starter-vault Base/types/frontmatter validation).
- `--version`; CI + license badges in the README.
- Honesty pass: README states Claude Code is the tested reference and other
  agents are supported by-design-not-exhaustively-tested; flags the Obsidian
  Bases version/filter caveat.

## [0.3.0] — 2026-07-14
Made the kit agent-agnostic (not Claude-only).
- The vault schema is now **`AGENTS.md`** (the cross-agent standard read by Codex,
  Antigravity, Gemini CLI, Cursor, …), with the full ingest/query/lint workflows
  embedded so any agent can run them via `wiki.py` — no Claude-specific skill
  required. `CLAUDE.md` (imports it via `@AGENTS.md`) and `GEMINI.md` are thin
  pointers so agents that look for those filenames still find it.
- The Claude Code skills remain as an optional one-line-trigger convenience;
  `install.sh` clarified as Claude-only. README/docs repositioned around "any agent".

## [0.2.0] — 2026-07-14
Reshaped around the LLM-wiki pattern (the project's actual center of gravity).
- Added `starter-vault/CLAUDE.md` — the generalized **schema** that configures the
  LLM as a disciplined wiki maintainer: three-layer architecture (raw sources /
  wiki / schema) and the **ingest / query / lint** workflows, with synthesis-page
  conventions so ingestion feeds a compounding synthesis, not just per-paper notes.
- Added `Synthesis/` layer to the starter vault (concept/topic pages that compound
  across sources) with an example page; `index.md` now catalogs both layers.
- New `docs/the-llm-wiki-pattern.md` — explains the pattern and **credits Andrej
  Karpathy** (links the original gist; his file is not bundled).
- README repositioned to lead with the pattern; added a Credits & prior-art section.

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
