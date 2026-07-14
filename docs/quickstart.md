# Quickstart

## 1. Install prerequisites
- Python 3.9+
- poppler-utils: `sudo apt install poppler-utils` (Debian/Ubuntu) or
  `brew install poppler` (macOS). This gives you `pdfinfo`, `pdftotext`, `pdftoppm`.

Check: `pdfinfo -v` should print a version.

## 2. Create your vault
```bash
cp -r starter-vault ~/my-wiki
cp wiki.py ~/my-wiki/
cd ~/my-wiki
```

## 3. Configure your topic
Edit `wiki.config.yaml`:
```yaml
project:
  name: "My Research Wiki"
  focus: "what you study, in one line"
```

## 4. Ingest PDFs
Drop PDFs into `Library/inbox/`, then:
```bash
python3 wiki.py scaffold --dry-run    # preview
python3 wiki.py scaffold              # create notes + covers
```

## 5. Fill the summaries
Each new note has `<!-- FILL -->` sections. Either:
- write them yourself, or
- use Claude Code: run `./install.sh` in the kit, then tell Claude *"ingest the
  new PDFs"* (the `ingest-pdf-reviews` skill does scaffold → agent-fill → finalize).

## 6. Browse
Open `~/my-wiki` in Obsidian → open **`Bookshelf.base`** → switch to the
**📕 PDF shelf** view for the cover-image bookshelf. Sort/filter by year,
journal, publisher, article type, or open-access.
