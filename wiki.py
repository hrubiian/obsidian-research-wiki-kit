#!/usr/bin/env python3
"""Obsidian Research Wiki Kit — turn PDFs into metadata-rich Obsidian notes.

A single-file, standard-library-only CLI. The only external requirements are the
poppler binaries `pdfinfo`, `pdftotext`, and `pdftoppm` (for covers), plus
network access to the free Crossref API for metadata enrichment.

Commands
  extract   PDF(s) -> bibliographic metadata JSON (DOI -> Crossref)
  apply     merge extracted metadata into note frontmatter
  scaffold  create draft notes (+ cover images) for not-yet-reviewed PDFs
  covers    render page-1 cover images for the Base card view

Everything topic-specific lives in wiki.config.yaml; see wiki.config.example.yaml.
"""
from __future__ import annotations
import argparse, datetime, json, os, re, shutil, subprocess, sys
import urllib.request, urllib.error, urllib.parse

__version__ = "0.5.0"
TODAY = datetime.date.today().isoformat()
CROSSREF = "https://api.crossref.org/works/"
OPENALEX = "https://api.openalex.org/works/doi:"
DOI_RE = re.compile(r"10\.\d{4,9}/[-._;()/:A-Za-z0-9]+")
MERGE_FIELDS = ["journal", "year", "doi", "publisher", "pub_type", "first_author",
                "volume", "issue", "pages", "issn", "field", "topics",
                "open_access", "oa_status"]
STOPWORDS = {"the", "a", "an", "of", "for", "and", "in", "on", "to", "with", "via",
             "using", "by", "into", "from", "as", "at", "is", "are", "based", "novel"}

# --------------------------------------------------------------------------- #
# Config (a small, dependency-free reader for a constrained YAML subset)
# --------------------------------------------------------------------------- #
DEFAULTS = {
    "project": {"name": "Research Wiki", "focus": ""},
    "paths": {"intake": "Library/inbox", "reviews": "Reviews", "covers": "Library/covers"},
    "note": {"relevance_section": "Relevance", "tags_hint": "4-7 topical tags in your field's vocabulary"},
    "crossref": {"mailto": ""},
    "covers": {"width": 500},
}


def _scalar(v: str):
    v = v.strip()
    if v and v[0] in "\"'" and v[-1] == v[0]:
        return v[1:-1]
    if v.lower() in ("true", "false"):
        return v.lower() == "true"
    if re.fullmatch(r"-?\d+", v):
        return int(v)
    return v


def _parse_yaml_config(text: str) -> dict:
    """Parse nested key: value maps (2+ levels, scalar leaves). Enough for the
    kit's config; not a general YAML parser."""
    root: dict = {}
    stack = [(-1, root)]
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip())
        key, sep, val = line.strip().partition(":")
        if not sep:
            continue
        while stack and indent <= stack[-1][0]:
            stack.pop()
        parent = stack[-1][1]
        if val.strip() == "":
            d: dict = {}
            parent[key.strip()] = d
            stack.append((indent, d))
        else:
            parent[key.strip()] = _scalar(val)
    return root


def load_config(path: str | None) -> dict:
    cfg = json.loads(json.dumps(DEFAULTS))  # deep copy
    for cand in ([path] if path else ["wiki.config.yaml", "wiki.config.yml"]):
        if cand and os.path.isfile(cand):
            user = _parse_yaml_config(open(cand, encoding="utf-8").read())
            for section, vals in user.items():
                if isinstance(vals, dict):
                    cfg.setdefault(section, {}).update(vals)
                else:
                    cfg[section] = vals
            break
    return cfg


def expand(cfg: dict, template: str) -> str:
    """Substitute {project.name} / {project.focus} style tokens from config."""
    def repl(m):
        sec, _, key = m.group(1).partition(".")
        return str(cfg.get(sec, {}).get(key, m.group(0))) if key else m.group(0)
    return re.sub(r"\{([a-z_]+\.[a-z_]+)\}", repl, template)


# --------------------------------------------------------------------------- #
# Extraction
# --------------------------------------------------------------------------- #
def sh(cmd: list[str]) -> str:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=60).stdout
    except Exception:
        return ""


def embedded(pdf: str) -> dict:
    meta = {}
    for line in sh(["pdfinfo", pdf]).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip().lower()] = v.strip()
    return meta


def page_count(pdf_meta: dict) -> int:
    for tok in pdf_meta.get("pages", "0").split():
        if tok.isdigit():
            return int(tok)
    return 0


def text_pages(pdf: str, first: int, last: int) -> str:
    return sh(["pdftotext", "-f", str(first), "-l", str(last), pdf, "-"])


def clean_doi(doi: str) -> str:
    doi = doi.strip().rstrip(".,;)]}>").rstrip(".")
    for tail in ("pdf", "html", "full", "epdf", "abstract"):
        if doi.lower().endswith(tail) and not doi.lower().endswith("/" + tail):
            doi = doi[: -len(tail)]
    return doi


def find_doi(pdf: str, em: dict) -> str | None:
    for src in (em.get("doi", ""), em.get("subject", ""), em.get("keywords", "")):
        m = DOI_RE.search(src or "")
        if m:
            return clean_doi(m.group(0))
    n = page_count(em) or 1
    for first, last in [(1, min(2, n)), (n, n), (1, n)]:  # first pages, last page, all
        m = DOI_RE.search(text_pages(pdf, first, last))
        if m:
            return clean_doi(m.group(0))
    return None


def crossref(doi: str, mailto: str = "") -> dict | None:
    ua = "obsidian-research-wiki-kit/1.0 (+https://github.com/)"
    if mailto:
        ua += f" mailto:{mailto}"
    req = urllib.request.Request(CROSSREF + urllib.parse.quote(doi), headers={"User-Agent": ua})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.load(r).get("message")
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError):
        return None


def openalex(doi: str, mailto: str = "") -> dict | None:
    """Fetch the OpenAlex Work for a DOI. Free, no key; `mailto` opts into the
    faster polite pool. Returns the work dict, or None on any failure."""
    url = OPENALEX + urllib.parse.quote(doi)
    if mailto:
        url += "?mailto=" + urllib.parse.quote(mailto)
    ua = "obsidian-research-wiki-kit/1.0 (+https://github.com/hrubiian/obsidian-research-wiki-kit)"
    req = urllib.request.Request(url, headers={"User-Agent": ua})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.load(r)
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError):
        return None


def _year(msg: dict):
    for key in ("published", "issued", "published-print", "published-online", "created"):
        parts = (msg.get(key) or {}).get("date-parts") or []
        if parts and parts[0] and parts[0][0]:
            return int(parts[0][0])
    return None


def _merge_openalex(r: dict, work: dict) -> None:
    """Fill topic/field/OA/citation fields that Crossref does poorly, from an
    OpenAlex Work. Bibliographic fields (journal, volume, …) stay from Crossref."""
    pt = work.get("primary_topic") or {}
    subfield = (pt.get("subfield") or {}).get("display_name")
    field = (pt.get("field") or {}).get("display_name")
    r["field"] = subfield or field or r.get("field")
    r["topics"] = [t.get("display_name") for t in (work.get("topics") or [])[:3] if t.get("display_name")]
    oa = work.get("open_access") or {}
    if "is_oa" in oa:
        r["open_access"] = bool(oa["is_oa"]) or None
    r["oa_status"] = oa.get("oa_status")
    if work.get("cited_by_count") is not None:
        r["citation_count"] = work["cited_by_count"]
    r["source"] = "crossref+openalex" if r["source"] == "crossref" else "openalex"


def normalize(pdf: str, em: dict, doi: str | None, msg: dict | None,
              work: dict | None = None) -> dict:
    r = {"file": pdf, "doi": doi, "title": None, "authors": [], "first_author": None,
         "journal": None, "year": None, "volume": None, "issue": None, "pages": None,
         "publisher": None, "pub_type": None, "issn": [], "field": None, "topics": [],
         "url": None, "open_access": None, "oa_status": None, "citation_count": None,
         "source": "none"}
    if msg:
        r["source"] = "crossref"
        r["title"] = (msg.get("title") or [None])[0]
        r["authors"] = [" ".join(x for x in (a.get("given"), a.get("family")) if x)
                        for a in msg.get("author", [])]
        r["journal"] = (msg.get("container-title") or [None])[0]
        r["year"] = _year(msg)
        r["volume"], r["issue"], r["pages"] = msg.get("volume"), msg.get("issue"), msg.get("page")
        r["publisher"], r["pub_type"] = msg.get("publisher"), msg.get("type")
        r["issn"] = msg.get("ISSN", []) or []
        r["field"] = (msg.get("subject") or [None])[0]
        r["url"] = msg.get("URL") or (f"https://doi.org/{doi}" if doi else None)
        r["citation_count"] = msg.get("is-referenced-by-count")
        r["open_access"] = any("creativecommons" in (l.get("URL") or "") for l in msg.get("license") or []) or None
    else:
        r["source"] = "pdfinfo" if em else "none"
        r["title"] = em.get("title") or None
        if em.get("author"):
            r["authors"] = [a.strip() for a in re.split(r";|,| and ", em["author"]) if a.strip()]
        if doi:
            r["url"] = f"https://doi.org/{doi}"
    if work:
        _merge_openalex(r, work)
    r["first_author"] = r["authors"][0] if r["authors"] else None
    return r


def extract_one(pdf: str, use_crossref: bool, mailto: str = "", use_openalex: bool = True) -> dict:
    em = embedded(pdf)
    doi = find_doi(pdf, em)
    msg = crossref(doi, mailto) if (use_crossref and doi) else None
    work = openalex(doi, mailto) if (use_crossref and use_openalex and doi) else None
    return normalize(pdf, em, doi, msg, work)


def iter_pdfs(path: str):
    if os.path.isfile(path):
        yield path
    else:
        for root, _, files in os.walk(path):
            for f in sorted(files):
                if f.lower().endswith(".pdf"):
                    yield os.path.join(root, f)


# --------------------------------------------------------------------------- #
# Frontmatter helpers
# --------------------------------------------------------------------------- #
def split_frontmatter(text: str):
    if not text.startswith("---"):
        return None, text
    end = text.find("\n---", 3)
    return (None, text) if end == -1 else (text[3:end], text[end:])


def yaml_scalar(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, list):
        def item(x):
            s = str(x)
            return '"' + s.replace('"', '\\"') + '"' if re.search(r'[:#\[\]{}",]', s) else s
        return "[" + ", ".join(item(x) for x in v) + "]"
    s = str(v)
    return '"' + s.replace('"', '\\"') + '"' if re.search(r'[:#\[\]{}",]|^\s|\s$', s) else s


def glob_md(reviews_dir: str):
    return [os.path.join(reviews_dir, f) for f in sorted(os.listdir(reviews_dir)) if f.endswith(".md")]


def merge_into_md(md: str, rec: dict, fields: list[str], overwrite: bool, dry: bool) -> list[str]:
    text = open(md, encoding="utf-8").read()
    fm, rest = split_frontmatter(text)
    if fm is None:
        return []
    present = {m.group(1) for m in (re.match(r"^([A-Za-z0-9_]+)\s*:", ln) for ln in fm.splitlines()) if m}
    additions, changed = [], []
    for key in fields:
        val = rec.get("first_author" if key == "first_author" else key)
        if val in (None, [], "") or (key in present and not overwrite):
            continue
        additions.append(f"{key}: {yaml_scalar(val)}")
        changed.append(key)
    if additions and not dry:
        open(md, "w", encoding="utf-8").write("---" + fm.rstrip("\n") + "\n" + "\n".join(additions) + "\n" + rest)
    return changed


def match_md_for_pdf(pdf: str, reviews_dir: str) -> str | None:
    base = os.path.basename(pdf)
    for f in glob_md(reviews_dir):
        if base in open(f, encoding="utf-8", errors="ignore").read():
            return f
    return None


# --------------------------------------------------------------------------- #
# Covers
# --------------------------------------------------------------------------- #
def render_cover(pdf: str, slug: str, covers_dir: str, width: int) -> str | None:
    if not shutil.which("pdftoppm"):
        return None
    os.makedirs(covers_dir, exist_ok=True)
    prefix = os.path.join(covers_dir, slug)
    out = prefix + ".png"
    try:
        r = subprocess.run(["pdftoppm", "-png", "-f", "1", "-l", "1", "-singlefile",
                            "-scale-to-x", str(width), "-scale-to-y", "-1", pdf, prefix],
                           capture_output=True, text=True, timeout=60)
    except Exception:
        return None
    return out if (r.returncode == 0 and os.path.isfile(out)) else None


# --------------------------------------------------------------------------- #
# Scaffold
# --------------------------------------------------------------------------- #
def slugify(rec: dict, pdf: str) -> str:
    author = (rec.get("first_author") or "").split()
    last = re.sub(r"[^A-Za-z]", "", author[-1]) if author else ""
    year = str(rec.get("year") or "")
    title = rec.get("title") or os.path.splitext(os.path.basename(pdf))[0]
    kw = [re.sub(r"[^A-Za-z0-9]", "", w) for w in title.split()]
    kw = [w for w in kw if w and w.lower() not in STOPWORDS][:4]
    parts = ([last.capitalize()] if last else []) + ([year] if year else []) + kw
    return "_".join(p for p in parts if p) or os.path.splitext(os.path.basename(pdf))[0]


def covered_dois(reviews_dir: str) -> set:
    dois = set()
    for f in glob_md(reviews_dir):
        for m in re.findall(r"10\.\d{4,9}/[-._;()/:A-Za-z0-9]+", open(f, encoding="utf-8", errors="ignore").read().lower()):
            dois.add(m.rstrip(".,);]"))
    return dois


def scaffold_body(cfg: dict, rec: dict, pdf_link: str, cover: str | None) -> str:
    cite = rec.get("journal") or ""
    if rec.get("volume"):
        cite += f", {rec['volume']}" + (f"({rec['issue']})" if rec.get("issue") else "")
    if rec.get("pages"):
        cite += f", {rec['pages']}"
    fm = ["---", "type: source-summary", "status: draft", "tags: []", f"updated: {TODAY}"]
    for k in MERGE_FIELDS:
        v = rec.get(k)
        if v not in (None, [], ""):
            fm.append(f"{k}: {yaml_scalar(v)}")
    fm.append(f'pdf: "[[{pdf_link}]]"')
    if cover:
        fm.append(f'cover: "[[{cover}]]"')
    fm.append("---")
    authors = ", ".join(rec.get("authors", [])) or (rec.get("first_author") or "—")
    doi = rec.get("doi")
    relevance = expand(cfg, cfg["note"]["relevance_section"])
    focus = cfg["project"].get("focus") or cfg["project"]["name"]
    body = f"""
# {rec.get('title') or slugify(rec, rec['file']).replace('_', ' ')}

## Metadata
- **Year:** {rec.get('year') or '—'}
- **Journal:** {cite or '—'}
- **DOI:** {f'[{doi}](https://doi.org/{doi})' if doi else '—'}
- **PDF:** [[{pdf_link}|Open PDF]]
- **Authors:** {authors}

## Abstract Overview
<!-- FILL: 3-5 sentences summarizing the paper's aim, approach, and headline result, read from the PDF. -->

## Key Findings
<!-- FILL: bulleted key methods/results, keeping quantitative detail (numbers, conditions). -->

## {relevance}
<!-- FILL: how this informs {focus}. If only tangential, say so briefly and honestly. -->

## Related Pages
<!-- FILL: 3-6 [[WikiLinks]] to related existing wiki pages (see index.md for candidates). -->
"""
    return "\n".join(fm) + body


def scaffold(cfg: dict, path: str, reviews_dir: str, covers_dir: str, use_crossref: bool,
             make_cover: bool, dry: bool, use_openalex: bool = True) -> list[dict]:
    dois = covered_dois(reviews_dir)
    linked = "\n".join(open(f, encoding="utf-8", errors="ignore").read() for f in glob_md(reviews_dir)).lower()
    existing = {f.lower() for f in os.listdir(reviews_dir)}
    created = []
    for pdf in iter_pdfs(path):
        base = os.path.basename(pdf)
        if base.lower() in linked:
            print(f"· skip (already linked): {base}")
            continue
        rec = extract_one(pdf, use_crossref, cfg["crossref"].get("mailto", ""), use_openalex)
        doi = (rec.get("doi") or "").lower()
        if doi and doi in dois:
            print(f"· skip (DOI already reviewed): {base}")
            continue
        slug = slugify(rec, pdf)
        name = slug + ".md"
        n = 2
        while name.lower() in existing:
            name = f"{slug}_{n}.md"; n += 1
        existing.add(name.lower())
        if doi:
            dois.add(doi)
        cover = render_cover(pdf, slug, covers_dir, cfg["covers"]["width"]) if (make_cover and not dry) else None
        out = os.path.join(reviews_dir, name)
        if not dry:
            open(out, "w", encoding="utf-8").write(scaffold_body(cfg, rec, pdf, cover))
        rec["_note"] = out
        created.append(rec)
        print(f"{'(dry-run) ' if dry else ''}drafted: {name}  <- {base}")
    return created


# --------------------------------------------------------------------------- #
# init — scaffold a new vault from the bundled starter template
# --------------------------------------------------------------------------- #
def cmd_init(target: str) -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    template = os.path.join(here, "starter-vault")
    if not os.path.isdir(template):
        sys.exit("error: starter-vault template not found next to wiki.py — run `init` "
                 "from the cloned repo (git clone … && cd … && python3 wiki.py init <path>)")
    if os.path.exists(target):
        sys.exit(f"error: {target} already exists — choose a new path")
    shutil.copytree(template, target)
    shutil.copy(os.path.join(here, "wiki.py"), os.path.join(target, "wiki.py"))
    print(f"created vault: {target}")
    print("next:\n"
          f"  1. edit {os.path.join(target, 'wiki.config.yaml')}  (project.name / project.focus)\n"
          f"  2. open {target} in Obsidian\n"
          "  3. drop PDFs into Library/inbox/, then:  python3 wiki.py scaffold")


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def main():
    ap = argparse.ArgumentParser(prog="wiki", description=__doc__.splitlines()[0])
    ap.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    ap.add_argument("--config", help="path to wiki.config.yaml (default: ./wiki.config.yaml)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    ini = sub.add_parser("init", help="create a new wiki vault from the bundled starter template")
    ini.add_argument("path", help="directory to create for the new vault (must not exist)")

    ex = sub.add_parser("extract", help="PDF(s) -> metadata JSON")
    ex.add_argument("path", nargs="?", help="PDF or folder (default: config paths.intake)")
    ex.add_argument("--out"); ex.add_argument("--no-crossref", action="store_true")
    ex.add_argument("--no-openalex", action="store_true", help="skip OpenAlex topic/OA/citation enrichment")

    ap_ = sub.add_parser("apply", help="merge metadata JSON into note frontmatter")
    ap_.add_argument("json"); ap_.add_argument("--reviews-dir")
    ap_.add_argument("--fields", default=",".join(MERGE_FIELDS))
    ap_.add_argument("--overwrite", action="store_true"); ap_.add_argument("--dry-run", action="store_true")

    sc = sub.add_parser("scaffold", help="create draft notes (+covers) for new PDFs")
    sc.add_argument("path", nargs="?"); sc.add_argument("--reviews-dir"); sc.add_argument("--covers-dir")
    sc.add_argument("--no-crossref", action="store_true"); sc.add_argument("--no-cover", action="store_true")
    sc.add_argument("--no-openalex", action="store_true")
    sc.add_argument("--dry-run", action="store_true"); sc.add_argument("--emit")

    cv = sub.add_parser("covers", help="render page-1 cover images")
    cv.add_argument("path", nargs="?"); cv.add_argument("--covers-dir")

    args = ap.parse_args()
    if args.cmd == "init":
        return cmd_init(args.path)

    cfg = load_config(args.config)
    if not (shutil.which("pdfinfo") and shutil.which("pdftotext")):
        sys.exit("error: pdfinfo/pdftotext (poppler-utils) not found on PATH")

    if args.cmd == "extract":
        path = args.path or cfg["paths"]["intake"]
        recs = [extract_one(p, not args.no_crossref, cfg["crossref"].get("mailto", ""),
                            not args.no_openalex) for p in iter_pdfs(path)]
        out = recs if (len(recs) != 1 or os.path.isdir(path)) else recs[0]
        blob = json.dumps(out, indent=2, ensure_ascii=False)
        if args.out:
            open(args.out, "w", encoding="utf-8").write(blob)
            print(f"wrote {len(recs)} record(s) -> {args.out}", file=sys.stderr)
        else:
            print(blob)

    elif args.cmd == "apply":
        reviews = args.reviews_dir or cfg["paths"]["reviews"]
        data = json.load(open(args.json, encoding="utf-8"))
        recs = data if isinstance(data, list) else [data]
        fields = [f.strip() for f in args.fields.split(",") if f.strip()]
        for rec in recs:
            md = match_md_for_pdf(rec["file"], reviews)
            if not md:
                print(f"· no note references {os.path.basename(rec['file'])}", file=sys.stderr); continue
            changed = merge_into_md(md, rec, fields, args.overwrite, args.dry_run)
            print(f"{'(dry-run) ' if args.dry_run else ''}{os.path.basename(md)}: {', '.join(changed) or 'no change'}")

    elif args.cmd == "scaffold":
        path = args.path or cfg["paths"]["intake"]
        reviews = args.reviews_dir or cfg["paths"]["reviews"]
        covers = args.covers_dir or cfg["paths"]["covers"]
        os.makedirs(reviews, exist_ok=True)
        drafts = scaffold(cfg, path, reviews, covers, not args.no_crossref, not args.no_cover,
                          args.dry_run, not args.no_openalex)
        print(f"\n{len(drafts)} draft note(s) {'would be ' if args.dry_run else ''}created", file=sys.stderr)
        if args.emit and not args.dry_run:
            slim = [{"note": d["_note"], "pdf": d["file"], "doi": d.get("doi"), "title": d.get("title")} for d in drafts]
            open(args.emit, "w", encoding="utf-8").write(json.dumps(slim, indent=2, ensure_ascii=False))
            print(f"wrote draft list -> {args.emit}", file=sys.stderr)

    elif args.cmd == "covers":
        path = args.path or cfg["paths"]["intake"]
        covers = args.covers_dir or cfg["paths"]["covers"]
        n = 0
        for pdf in iter_pdfs(path):
            slug = os.path.splitext(os.path.basename(pdf))[0]
            if render_cover(pdf, slug, covers, cfg["covers"]["width"]):
                n += 1; print(f"cover: {slug}.png")
        print(f"\nrendered {n} cover(s) -> {covers}", file=sys.stderr)


if __name__ == "__main__":
    main()
