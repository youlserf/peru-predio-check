#!/usr/bin/env sh
set -eu

SKILL_NAME="sunarp-property-lookup"
SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
SRC="$SCRIPT_DIR/skills/$SKILL_NAME"
AGENT="all"
DRY_RUN=0

usage() {
  cat <<EOF
Usage: ./install.sh [--agent agents|claude|codex|opencode|antigravity|gemini|all] [--dry-run]
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --agent)
      AGENT="${2:-}"
      shift 2
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

install_to() {
  dest="$1/$SKILL_NAME"
  if [ "$DRY_RUN" -eq 1 ]; then
    echo "[dry-run] copy $SRC -> $dest"
    return 0
  fi
  mkdir -p "$1"
  rm -rf "$dest"
  cp -R "$SRC" "$dest"
  echo "installed: $dest"
}

case "$AGENT" in
  agents)      install_to "$HOME/.agents/skills" ;;
  claude)      install_to "$HOME/.claude/skills" ;;
  codex)       install_to "$HOME/.codex/skills" ;;
  opencode)    install_to "$HOME/.config/opencode/skills" ;;
  antigravity) install_to "$HOME/.gemini/antigravity/skills" ;;
  gemini)      install_to "$HOME/.gemini/skills" ;;
  all)
    install_to "$HOME/.agents/skills"
    install_to "$HOME/.claude/skills"
    install_to "$HOME/.codex/skills"
    install_to "$HOME/.config/opencode/skills"
    install_to "$HOME/.gemini/antigravity/skills"
    install_to "$HOME/.gemini/skills"
    ;;
  *)
    echo "Unknown agent: $AGENT" >&2
    usage >&2
    exit 2
    ;;
esac
