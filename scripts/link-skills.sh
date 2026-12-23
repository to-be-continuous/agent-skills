#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET_DIR="${HOME}/.agents/skills"
mkdir -p "$TARGET_DIR"

for skill_dir in "$REPO_ROOT"/generic/* "$REPO_ROOT"/projects/*; do
  [[ -d "$skill_dir" && -f "$skill_dir/SKILL.md" ]] || continue
  name="$(basename "$skill_dir")"
  ln -sfn "$skill_dir" "$TARGET_DIR/$name"
  echo "Linked: $TARGET_DIR/$name -> $skill_dir"
done
