# Customizing for your topic

The kit is topic-agnostic. Most customization is one file; deeper tweaks are
listed below.

## 1. The config (almost always enough)
Edit `wiki.config.yaml`:
- `project.name` — appears in note headings and the AI prompt.
- `project.focus` — the single most important setting; it tells the AI how to
  judge each paper's relevance. Write it specifically, e.g.
  *"single-cell RNA-seq methods for tumor microenvironment profiling"* rather
  than *"biology"*.
- `note.relevance_section` — rename the per-paper "why it matters" heading.
- `note.tags_hint` — nudge the tag vocabulary toward your field.

## 2. Which metadata columns you keep
`wiki.py apply --fields doi,publisher,pub_type,open_access` writes only the keys
you want. To change the default set, edit `MERGE_FIELDS` at the top of `wiki.py`.

## 3. Add a metadata field
Crossref returns much more (abstract, funder, references, etc.). In `wiki.py`,
add the field in `normalize()`, then add its key to `MERGE_FIELDS` and register
its type in `.obsidian/types.json` to filter on it in the Base.

## 4. Change the note template
The body sections (`Abstract Overview`, `Key Findings`, the relevance section,
`Related Pages`) are defined in `scaffold_body()` in `wiki.py` and mirrored in
`skills/ingest-pdf-reviews/references/fill_prompt.md`. Edit both to keep the
scaffold and the AI in sync.

## 5. Add a Base view
`Bookshelf.base` is plain YAML. Copy a view block and change its `filters`/`sort`
— e.g. a shelf for one sub-topic tag:
```yaml
  - type: cards
    name: 🧫 Method papers
    image: note.cover
    filters:
      and:
        - file.hasTag("methods")
    order: [file.name, year, journal, pdf]
    sort:
      - property: formula.shelf_date
        direction: DESC
```

## 6. Non-Obsidian use
`wiki.py extract`/`apply` are editor-agnostic — the JSON and the Markdown+YAML
frontmatter work with any tool. Only the `Bookshelf.base` and `.obsidian/` config
are Obsidian-specific.
