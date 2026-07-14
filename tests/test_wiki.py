"""Unit tests for wiki.py — pure logic only (no PDFs, no network), so they run
fast in CI without poppler or internet."""
import wiki


# ---- config & token expansion ------------------------------------------------

def test_version_present():
    assert wiki.__version__


def test_load_config_merges_over_defaults(tmp_path):
    cfg_file = tmp_path / "wiki.config.yaml"
    cfg_file.write_text(
        'project:\n  name: "My Wiki"\n  focus: "x-ray optics"\n'
        'paths:\n  reviews: "Papers"\n',
        encoding="utf-8",
    )
    cfg = wiki.load_config(str(cfg_file))
    # user values win
    assert cfg["project"]["name"] == "My Wiki"
    assert cfg["project"]["focus"] == "x-ray optics"
    assert cfg["paths"]["reviews"] == "Papers"
    # unspecified keys fall back to defaults
    assert cfg["paths"]["intake"] == "Library/inbox"
    assert cfg["covers"]["width"] == 500


def test_config_scalar_types(tmp_path):
    cfg_file = tmp_path / "wiki.config.yaml"
    cfg_file.write_text("covers:\n  width: 720\n", encoding="utf-8")
    cfg = wiki.load_config(str(cfg_file))
    assert cfg["covers"]["width"] == 720
    assert isinstance(cfg["covers"]["width"], int)


def test_expand_tokens():
    cfg = {"project": {"name": "Foo"}}
    assert wiki.expand(cfg, "Relevance to {project.name}") == "Relevance to Foo"
    assert wiki.expand(cfg, "no tokens here") == "no tokens here"
    # unknown token is left untouched, not crashed
    assert wiki.expand(cfg, "{project.missing}") == "{project.missing}"


# ---- DOI handling ------------------------------------------------------------

def test_doi_regex_matches():
    text = "see https://doi.org/10.1038/s41586-025-08738-0 for details"
    m = wiki.DOI_RE.search(text)
    assert m and m.group(0) == "10.1038/s41586-025-08738-0"


def test_clean_doi_strips_trailing_punctuation():
    assert wiki.clean_doi("10.1234/abc);") == "10.1234/abc"
    assert wiki.clean_doi("10.1038/s41586-025-08738-0.") == "10.1038/s41586-025-08738-0"


# ---- slug & yaml -------------------------------------------------------------

def test_slugify():
    rec = {"first_author": "Jane Q. Doe", "year": 2021, "title": "A Great Study of Things"}
    assert wiki.slugify(rec, "foo.pdf") == "Doe_2021_Great_Study_Things"


def test_slugify_keywords_from_filename_when_no_metadata():
    # no metadata → keywords derived from the filename (non-alphanumerics dropped)
    assert wiki.slugify({}, "some-paper.pdf") == "somepaper"


def test_slugify_falls_back_to_basename_when_all_stopwords():
    # every title token is a stopword → fall back to the raw basename
    assert wiki.slugify({}, "the of.pdf") == "the of"


def test_yaml_scalar_quoting():
    assert wiki.yaml_scalar("simple") == "simple"
    assert wiki.yaml_scalar("has: colon") == '"has: colon"'
    assert wiki.yaml_scalar(2024) == "2024"
    assert wiki.yaml_scalar(True) == "true"
    assert wiki.yaml_scalar(["a", "b"]) == "[a, b]"
    # list items containing YAML-special chars get quoted
    assert wiki.yaml_scalar(["a", "b, c"]) == '[a, "b, c"]'


# ---- Crossref normalization --------------------------------------------------

def test_normalize_from_crossref_message():
    msg = {
        "title": ["A Title"],
        "author": [{"given": "Ada", "family": "Lovelace"}, {"given": "B", "family": "C"}],
        "container-title": ["Journal of Things"],
        "issued": {"date-parts": [[2020, 5, 1]]},
        "volume": "12", "issue": "3", "page": "45-67",
        "publisher": "Example Press", "type": "journal-article",
        "ISSN": ["1234-5678"], "is-referenced-by-count": 9,
        "license": [{"URL": "https://creativecommons.org/licenses/by/4.0/"}],
    }
    rec = wiki.normalize("f.pdf", {}, "10.1/x", msg)
    assert rec["source"] == "crossref"
    assert rec["journal"] == "Journal of Things"
    assert rec["year"] == 2020
    assert rec["first_author"] == "Ada Lovelace"
    assert rec["authors"][1] == "B C"
    assert rec["pub_type"] == "journal-article"
    assert rec["open_access"] is True


def test_normalize_offline_fallback():
    rec = wiki.normalize("f.pdf", {"title": "Embedded Title"}, None, None)
    assert rec["source"] == "pdfinfo"
    assert rec["title"] == "Embedded Title"
    assert rec["journal"] is None


def test_normalize_merges_openalex_over_crossref():
    msg = {"container-title": ["J"], "type": "journal-article", "is-referenced-by-count": 2}
    work = {
        "primary_topic": {"subfield": {"display_name": "Molecular Biology"},
                          "field": {"display_name": "Biochem"}},
        "topics": [{"display_name": f"T{i}"} for i in range(4)],
        "open_access": {"is_oa": True, "oa_status": "gold"},
        "cited_by_count": 42,
    }
    rec = wiki.normalize("f.pdf", {}, "10.1/x", msg, work)
    assert rec["journal"] == "J"                      # bibliographic stays from Crossref
    assert rec["field"] == "Molecular Biology"        # subfield preferred
    assert rec["topics"] == ["T0", "T1", "T2"]        # top 3 only
    assert rec["oa_status"] == "gold"
    assert rec["open_access"] is True
    assert rec["citation_count"] == 42                # OpenAlex overrides Crossref's 2
    assert rec["source"] == "crossref+openalex"


def test_normalize_openalex_field_fallback_and_not_oa():
    work = {"primary_topic": {"field": {"display_name": "Physics"}}, "topics": [],
            "open_access": {"is_oa": False, "oa_status": "closed"}, "cited_by_count": 0}
    rec = wiki.normalize("f.pdf", {}, "10.1/x", None, work)   # no Crossref message
    assert rec["field"] == "Physics"                  # falls back to field when no subfield
    assert rec["open_access"] is None                 # not OA -> None (absence, not "closed")
    assert rec["oa_status"] == "closed"
    assert rec["source"] == "openalex"


# ---- frontmatter merge (no-clobber, dry-run) --------------------------------

def _note(tmp_path, body="---\ntype: source-summary\njournal: Existing Journal\n---\n# T\n"):
    p = tmp_path / "note.md"
    p.write_text(body, encoding="utf-8")
    return p


def test_merge_adds_missing_but_not_existing(tmp_path):
    p = _note(tmp_path)
    rec = {"journal": "New Journal", "doi": "10.1/x", "year": 2021}
    changed = wiki.merge_into_md(str(p), rec, ["journal", "doi", "year"], overwrite=False, dry=False)
    text = p.read_text(encoding="utf-8")
    assert "journal" not in changed          # already present, left alone
    assert "doi" in changed and "year" in changed
    assert "journal: Existing Journal" in text   # not clobbered
    assert "doi: 10.1/x" in text
    assert "year: 2021" in text


def test_merge_overwrite(tmp_path):
    p = _note(tmp_path)
    changed = wiki.merge_into_md(str(p), {"journal": "New"}, ["journal"], overwrite=True, dry=False)
    assert "journal" in changed
    assert "New" in p.read_text(encoding="utf-8")


def test_merge_dry_run_does_not_write(tmp_path):
    p = _note(tmp_path)
    before = p.read_text(encoding="utf-8")
    changed = wiki.merge_into_md(str(p), {"doi": "10.1/x"}, ["doi"], overwrite=False, dry=True)
    assert "doi" in changed                  # reported...
    assert p.read_text(encoding="utf-8") == before   # ...but nothing written


def test_merge_skips_note_without_frontmatter(tmp_path):
    p = tmp_path / "plain.md"
    p.write_text("# no frontmatter here\n", encoding="utf-8")
    assert wiki.merge_into_md(str(p), {"doi": "10.1/x"}, ["doi"], overwrite=False, dry=False) == []


# ---- scaffold body -----------------------------------------------------------

def test_scaffold_body_uses_config_and_stubs():
    cfg = dict(wiki.DEFAULTS)
    cfg["project"] = {"name": "Foo Lab", "focus": "widgets"}
    cfg["note"] = {"relevance_section": "Relevance to {project.name}", "tags_hint": ""}
    rec = {"file": "p.pdf", "title": "Paper", "journal": "J", "year": 2020, "doi": "10.1/x", "authors": ["A B"]}
    body = wiki.scaffold_body(cfg, rec, "Library/inbox/p.pdf", cover="Library/covers/p.png")
    assert "## Relevance to Foo Lab" in body
    assert "<!-- FILL" in body
    assert 'pdf: "[[Library/inbox/p.pdf]]"' in body
    assert 'cover: "[[Library/covers/p.png]]"' in body
    assert "status: draft" in body
