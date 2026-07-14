# Configuration

All topic-specific settings live in `wiki.config.yaml` (in your vault). `wiki.py`
and the skills read it; CLI flags override individual values. The format is a
small key: value subset of YAML — nested maps with scalar leaves.

```yaml
project:
  name: "My Research Wiki"      # used in note headings and the AI fill-prompt
  focus: "one line about what you study"   # steers the per-paper relevance section

paths:
  intake: "Library/inbox"       # where you drop new PDFs
  reviews: "Reviews"            # where notes are created
  covers: "Library/covers"      # where cover images are written

note:
  relevance_section: "Relevance to {project.name}"   # {project.*} is substituted
  tags_hint: "4-7 topical tags in your field's vocabulary"

crossref:
  mailto: ""                    # optional: your email → Crossref & OpenAlex "polite pools"

covers:
  width: 500                    # cover thumbnail width in px
```

## Notes
- **`project.focus`** is the most important field — it's what the AI uses to
  decide *how* each paper relates to your work. Be specific.
- **`{project.name}` / `{project.focus}`** tokens are expanded anywhere in the
  `note` section (e.g. the relevance heading becomes "Relevance to My Research Wiki").
- Paths are relative to the vault root (where you run `wiki.py`).
- Override per-run with flags: `--reviews-dir`, `--covers-dir`, `--fields`,
  `--config <path>`.
