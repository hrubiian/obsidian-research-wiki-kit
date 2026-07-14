---
name: pdf-metadata-to-json
description: >-
  Extract bibliographic metadata (journal, authors, year, DOI, volume, issue,
  pages, publisher, type, ISSN) plus topics/field, open-access status, and
  citation count (via Crossref + OpenAlex) from PDF files into JSON, and
  optionally merge it into Obsidian note frontmatter to enrich a research wiki's
  Base (bookshelf). Use whenever the user wants to parse/extract metadata from
  PDFs, populate/backfill note frontmatter properties from PDFs, look up a
  paper's Crossref record from its DOI, batch-process a PDF library, or add
  filterable columns (publisher, pub_type, doi, first_author, open_access) to
  the Base. This is for CITATION/BIBLIOGRAPHIC metadata, not a PDF's body text,
  highlights, or annotations.
---

# PDF bibliographic metadata → JSON (→ note frontmatter)

Part of the **Obsidian Research Wiki Kit**. The engine is the kit's `wiki.py`
CLI (run from your vault root). Do not re-implement its logic inline.

Why DOI→Crossref: publisher PDFs expose inconsistent embedded metadata, but a
paper's **DOI** resolves via the free Crossref API to clean, canonical fields.

## Requirements
- `pdfinfo`, `pdftotext` (poppler-utils) on PATH.
- Network access to `api.crossref.org` and `api.openalex.org` (degrades gracefully offline).
- Topic settings come from `wiki.config.yaml` in the vault.

## Workflow

### 1 — Extract metadata to JSON
```bash
python3 wiki.py extract <pdf-or-dir> --out meta.json      # dir defaults to config paths.intake
python3 wiki.py extract <pdf> --no-crossref               # offline (embedded metadata only)
```
Sanity-check: most records should have `"source": "crossref"`. A `pdfinfo`/`none`
source means no DOI resolved — inspect that PDF (see Edge cases).

### 2 — Merge into note frontmatter (optional)
```bash
python3 wiki.py apply meta.json --dry-run        # preview which note gets which keys
python3 wiki.py apply meta.json                  # write (adds only MISSING keys)
python3 wiki.py apply meta.json --overwrite      # also replace existing keys
python3 wiki.py apply meta.json --fields doi,publisher,pub_type,open_access
```
Each record matches the note that links its PDF (by basename). Existing
`journal`/`year` are left untouched unless `--overwrite`. `--reviews-dir`
overrides `config paths.reviews`.

### 3 — Surface new properties in the Base
Adding frontmatter keys doesn't auto-show them. Register the type in
`.obsidian/types.json` and add a column/filter to `Bookshelf.base` — see
`references/base_and_types.md`.

## Output schema
Full field-by-field notes in `references/crossref_fields.md`. Key fields:
`doi, title, authors, first_author, journal, year, volume, issue, pages,
publisher, pub_type` (journal-article vs posted-content/preprint), `issn` — plus,
from OpenAlex: `field, topics, open_access, oa_status, citation_count`, and `source`.

## How extraction works
1. Embedded Info dict (`pdfinfo`) — cheap DOI/title source.
2. DOI search widened progressively: first pages → **last page** (some journals
   print the DOI only in the article-info footer) → whole document.
3. **Crossref** enrichment (bibliographic fields) if a DOI resolved and the network is up.
4. **OpenAlex** enrichment (topics/`field`, open-access status, citation count) —
   fills what Crossref leaves empty; never overwrites bibliographic fields. Skip
   with `--no-openalex`.

## Edge cases
- **No DOI / offline** → `source` is `pdfinfo`/`none`; only embedded Title/Author.
- **Preprints** → `pub_type: posted-content`, `journal` may be bioRxiv/etc.; that's correct.
- **Duplicate PDFs** → `apply` only touches the note that actually links the file.
- **`year` differs from filename** → Crossref reports the earliest registered date.

## Optional: annotations (a different task)
For a PDF's highlights/notes (not metadata),
[`mgmeyers/pdfannots2json`](https://github.com/mgmeyers/pdfannots2json)
(`npx --yes pdfannots2json file.pdf`) extracts them — but not journal/year/DOI.
