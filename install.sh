#!/bin/sh
# Install NEXUS as a personal Claude Code skill by linking this repository to ~/.claude/skills/nexus.
set -e
SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}/nexus"
if [ "$SRC" = "$DEST" ]; then echo "NEXUS is already installed at $DEST"; exit 0; fi
if [ -e "$DEST" ] || [ -L "$DEST" ]; then
  echo "Refusing to overwrite existing $DEST. Remove or rename it first." >&2; exit 1
fi
command -v python3 >/dev/null 2>&1 || echo "Warning: python3 not found; NEXUS hooks and checks need it." >&2
mkdir -p "$(dirname "$DEST")"
ln -s "$SRC" "$DEST"
echo "Linked $DEST -> $SRC. Type /nexus in Claude Code to start."
