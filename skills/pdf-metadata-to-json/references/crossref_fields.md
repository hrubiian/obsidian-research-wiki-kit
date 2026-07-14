# Field schema & Crossref mapping

Records from `wiki.py extract` use these keys. With a resolved DOI
(`source: "crossref"`) values come from the Crossref `message` object; offline
(`pdfinfo`/`none`) only `file`, `doi`, `title`, `authors` may be filled.

| output key | Crossref source | notes |
|---|---|---|
| `file` | — | path passed in; `apply` uses it to find the linked note |
| `doi` | `DOI` / PDF text | resolution key |
| `title` | `title[0]` | |
| `authors` / `first_author` | `author[].given + family` / first | |
| `journal` | `container-title[0]` | venue name |
| `year` | first of `published`/`issued`/… → `date-parts[0][0]` | earliest registered year |
| `volume` `issue` `pages` | `volume` `issue` `page` | |
| `publisher` | `publisher` | |
| `pub_type` | `type` | `journal-article`, `posted-content` (preprint), `book-chapter`, … |
| `issn` | `ISSN[]` | print + electronic |
| `field` | `subject[0]` | Crossref rarely populates this now; often `null` |
| `url` | `URL` | canonical `https://doi.org/…` |
| `open_access` | derived from a `creativecommons` license URL | `true` or `null` |
| `citation_count` | `is-referenced-by-count` | |
| `source` | — | `crossref` / `pdfinfo` / `none` |

## Crossref API
- `GET https://api.crossref.org/works/{doi}` → `{ "message": { … } }`. No key.
- Set `crossref.mailto` in `wiki.config.yaml` to use the faster "polite pool".

## Extending the schema
Add a field in `normalize()` in `wiki.py`; to write it to notes, add its key to
`MERGE_FIELDS` (top of `wiki.py`) and to `--fields`.
