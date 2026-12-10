#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC_DIR="$SCRIPT_DIR/skills"

MODE="all"
PROJECT_LOCAL=0

for arg in "$@"; do
  case "$arg" in
    --creator) MODE="creator" ;;
    --all) MODE="all" ;;
    --project) PROJECT_LOCAL=1 ;;
    -h|--help)
      echo "Usage: bash install_antigem_mobile.sh [--creator | --all] [--project]"
      echo "  --creator  Install 40 Creator, Editing, Coding, REA & Security skills (lighter for mobile)"
      echo "  --all      Install all 66 skills (default)"
      echo "  --project  Also copy skills into current directory (.claude/skills & .agents/skills)"
      exit 0
      ;;
  esac
done

CREATOR_SKILLS=("building-data-apps" "canva-brand-check" "canva-bulk-create" "canva-cli" "canva-design-feedback" "canva-edit-design" "canva-implement-feedback" "canva-resize-for-social-media" "chatgpt-apps" "data-autocleaning" "figma" "figma-implement-design" "gepeto" "gravitas" "gravitas-highstakes" "gravitas-python" "gravitas-typescript" "imagegen" "managing-python-dependencies" "ml-best-practices" "motion-graphics-director" "notebook-guidance" "openai-docs" "pinokio" "plugin-creator" "rea-analysis-optimization" "rea-changelog-update" "rea-ci-tests-audit" "rea-tool-design" "reanimate" "reverse-engineer-anything" "review-agent" "schema-mapping" "security-best-practices" "security-threat-model" "skill-creator" "skill-installer" "skill-repair" "sora" "thumbnail-director")

if [ ! -d "$SRC_DIR" ]; then
  echo "Error: skills directory not found at $SRC_DIR"
  exit 1
fi

TARGETS=("$HOME/.gemini/antigravity/skills" "$HOME/.claude/skills" "$HOME/.codex/skills" "$HOME/.config/opencode/skills" "$HOME/.agents/skills")
if [ "$PROJECT_LOCAL" -eq 1 ]; then
  TARGETS=("$(pwd)/.agents/skills" "$(pwd)/.claude/skills")
fi

install_one() {
  local name="$1"
  local src="$SRC_DIR/$name"
  if [ ! -d "$src" ]; then
    return
  fi
  for t in "${TARGETS[@]}"; do
    mkdir -p "$t"
    rm -rf "$t/$name"
    cp -R "$src" "$t/$name"
  done
}

count=0
if [ "$MODE" = "creator" ]; then
  echo "Installing Creator & Coding Skills Pack (40 skills)..."
  for s in "${CREATOR_SKILLS[@]}"; do
    install_one "$s"
    count=$((count + 1))
  done
else
  echo "Installing Complete Mega Skills Pack (66 skills)..."
  for d in "$SRC_DIR"/*; do
    [ -d "$d" ] || continue
    name="$(basename "$d")"
    install_one "$name"
    count=$((count + 1))
  done
fi

echo ""
echo "Done! Installed $count skills into:"
for t in "${TARGETS[@]}"; do
  echo "  - $t"
done
echo "Restart AntiGem / Claude Code / Codex session if skills list doesn't refresh immediately."
