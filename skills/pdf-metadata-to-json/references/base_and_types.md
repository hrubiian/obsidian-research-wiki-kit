# Exposing new frontmatter properties in the Base

Adding a key to frontmatter makes the data present, but the bookshelf won't show
or filter on it until you (1) register the property type and (2) add it to a view.

## 1. Register the type — `.obsidian/types.json`
Under `"types"`, add each new property (`text`, `number`, `date`, `checkbox`,
`multitext`). The starter vault pre-registers the common ones. Example:
```json
"pub_type": "text",
"open_access": "checkbox",
"citation_count": "number"
```

## 2. Add a column / filter — `Bookshelf.base`
This kit's Bases dialect (Obsidian 1.9+):
- In a view's `order`/`sort`, reference frontmatter properties by **bare name**
  (`publisher`, `year`); use `file.name` / `formula.<name>` for file/formula refs.
- In the top-level `properties:` block and in `formulas:`/`filters:`, use the
  `note.` / `file.` / `formula.` prefix.
- Robust folder filter: `file.path.startsWith("Reviews/")`.

Example — a view of just the preprints:
```yaml
  - type: table
    name: 📄 Preprints
    filters:
      and:
        - note.pub_type == "posted-content"
    order:
      - file.name
      - year
      - journal
```

After editing, re-open the Base in Obsidian (it reloads on file change). If a
column is blank, it's almost always a prefix mismatch — try the other form.

## Link properties (pdf, cover)
`pdf` and `cover` hold `"[[path]]"` values. Obsidian renders them as clickable
links; the cards `image: note.cover` setting uses the cover as the card image.
No `types.json` entry is needed for link rendering.
