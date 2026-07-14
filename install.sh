#!/usr/bin/env bash
# Install the Claude Code skills for the Obsidian Research Wiki Kit.
# This is a CONVENIENCE FOR CLAUDE CODE ONLY — it gives a one-line "ingest the new
# PDFs" trigger. Other agents (Codex, Antigravity, Gemini CLI, Cursor, …) need no
# install: they read the vault's AGENTS.md, which contains the full workflow.
# Usage: ./install.sh [skills-dest]   (default: ~/.claude/skills)
set -euo pipefail

KIT_DIR="$(cd "$(dirname "$0")" && pwd)"
SKILLS_DEST="${1:-$HOME/.claude/skills}"

mkdir -p "$SKILLS_DEST"
for s in pdf-metadata-to-json ingest-pdf-reviews; do
  rm -rf "${SKILLS_DEST:?}/$s"
  cp -r "$KIT_DIR/skills/$s" "$SKILLS_DEST/"
  echo "installed skill: $s  ->  $SKILLS_DEST/$s"
done

cat <<EOF

Skills installed. To create a wiki:
  cp -r "$KIT_DIR/starter-vault" ~/my-wiki
  cp "$KIT_DIR/wiki.py" ~/my-wiki/
  \$EDITOR ~/my-wiki/wiki.config.yaml     # set project.name and project.focus
  # open ~/my-wiki in Obsidian, drop PDFs into Library/inbox/, then:
  cd ~/my-wiki && python3 wiki.py scaffold

Requires poppler-utils (pdfinfo/pdftotext/pdftoppm) on PATH.
EOF
