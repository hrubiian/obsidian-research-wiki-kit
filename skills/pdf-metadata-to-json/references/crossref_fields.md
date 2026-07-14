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
| `field` | **OpenAlex** `primary_topic.subfield` (fallback `field`) | Crossref's `subject` is usually empty, so this is filled from OpenAlex |
| `topics` | **OpenAlex** `topics[:3].display_name` | up to 3 topic labels — good for filtering/tagging |
| `url` | `URL` | canonical `https://doi.org/…` |
| `open_access` | **OpenAlex** `open_access.is_oa` (fallback: Crossref CC-license heuristic) | `true` or `null` |
| `oa_status` | **OpenAlex** `open_access.oa_status` | `gold` / `green` / `hybrid` / `bronze` / `closed` |
| `citation_count` | **OpenAlex** `cited_by_count` (fallback: Crossref `is-referenced-by-count`) | |
| `source` | — | `crossref+openalex` / `crossref` / `openalex` / `pdfinfo` / `none` |

## OpenAlex enrichment

Crossref is authoritative for the *bibliographic* fields (journal, volume, pages,
ISSN, publisher), but it stopped populating `subject`, so the `field` column would
be dead weight. [OpenAlex](https://openalex.org) (free, no key) fills the gaps:

- `GET https://api.openalex.org/works/doi:{doi}` → a Work object.
- Supplies **topics/field** (`primary_topic` → subfield/field/domain), a reliable
  **open-access** flag + status, and an up-to-date **citation count**.
- Crossref runs first; OpenAlex only fills topic/OA/citation fields — it never
  overwrites the bibliographic ones. Skip it with `--no-openalex`.
- Set `crossref.mailto` in `wiki.config.yaml` — the same address opts into both
  Crossref's and OpenAlex's faster "polite pools".

## Crossref API
- `GET https://api.crossref.org/works/{doi}` → `{ "message": { … } }`. No key.
- Set `crossref.mailto` in `wiki.config.yaml` to use the faster "polite pool".

## Extending the schema
Add a field in `normalize()` in `wiki.py`; to write it to notes, add its key to
`MERGE_FIELDS` (top of `wiki.py`) and to `--fields`.
