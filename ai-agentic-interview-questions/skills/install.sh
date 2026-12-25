#!/bin/sh
# Copy the skills in this folder into ~/.claude/skills (overwrites these two skills only).
set -e
cd "$(dirname "$0")"
for name in ai-interview-collect agentic-ai-interview-prep; do
  mkdir -p "$HOME/.claude/skills/$name"
  cp "$name/SKILL.md" "$HOME/.claude/skills/$name/SKILL.md"
  echo "installed $name"
done
