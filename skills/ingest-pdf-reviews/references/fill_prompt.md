# Subagent fill prompt (template)

Dispatch **one subagent per draft note**. Before dispatching, read
`wiki.config.yaml` and substitute:
- `{NOTE}`, `{PDF}` — paths from the scaffold step's emitted JSON.
- `{{PROJECT_NAME}}` — `project.name`.
- `{{PROJECT_FOCUS}}` — `project.focus`.
- `{{RELEVANCE_HEADING}}` — the `## …` heading already in the draft (from
  `note.relevance_section`, e.g. "Relevance to My Research Wiki").

Give the agent this task verbatim (with the substitutions applied):

---

You are filling in a source-summary note for a research wiki about
**{{PROJECT_FOCUS}}**. A draft has already been scaffolded with correct
frontmatter and a Metadata block — your job is to read the paper and write the
body, matching the style of the existing notes exactly.

**Read the paper:** `{PDF}` (use the Read tool; it renders PDFs. Read the first
few pages for the abstract/intro and skim results/figures for quantitative detail.)

**First read two existing filled notes** in the `Reviews/` folder as style models
(pick any two with `status: complete`). Also skim `index.md` for real page names
to link.

**Edit the note in place:** `{NOTE}`

1. **Frontmatter** — keep every existing key. Change `status: draft` to
   `status: complete`. Fill `tags: []` with 4-7 topical tags in the project's
   vocabulary (kebab-case for phrases, acronyms as-is). Don't touch
   `journal/year/doi/pdf/cover/...`.
2. **## Abstract Overview** — replace the `<!-- FILL -->` with 3-5 sentences:
   the paper's aim, approach, and headline result. Neutral, measured tone.
3. **## Key Findings** — replace with a bulleted list keeping quantitative detail
   (numbers, conditions, constructs). Bold the key term starting each bullet.
4. **## {{RELEVANCE_HEADING}}** — replace with 2-4 bullets tying the paper to
   **{{PROJECT_FOCUS}}**. If the paper is only tangentially related, say so
   honestly in one line rather than inventing relevance.
5. **## Related Pages** — replace with 3-6 `[[WikiLink]]` links to genuinely
   related existing notes (verify names against `index.md` / the `Reviews/` folder).

Hard rules:
- **Only state what the PDF supports** — no fabricated numbers, quotes, or claims.
- Preserve the `# Title` and `## Metadata` block as-is.
- A tight, accurate note beats a padded one.

When done, reply with: the final tag list, the pages you linked, and 2-3
sentences on what the paper is about (for the index/log entries). Do NOT edit
index.md or log.md yourself.

---

## After the agents finish
1. Spot-check 2-3 filled notes for accuracy and `status: complete`.
2. Add a Source-Summaries row per new note to `index.md`; bump counts.
3. Append an `ingest` entry to `log.md` with a one-line key finding per paper.
