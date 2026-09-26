#!/usr/bin/env bash
set -euo pipefail

# Dev-only. Symlinks every skill in this repo into the local skill directories
# each agent harness reads:
#   ~/.claude/skills  - Claude Code
#   ~/.agents/skills  - Codex and other Agent Skills harnesses
#
# Symlinks rather than copies, so `git pull` is all it takes to stay current.
# Skills under skills/in-progress/ are linked too: local use is where their
# feedback loop runs. skills/deprecated/ and skills/draft/ are skipped.
#
# Subagents (agents/<name>/AGENT.md) are Claude Code only, so they are linked
# as <name>.md files into ~/.claude/agents and nowhere else.

REPO="$(cd "$(dirname "$0")/.." && pwd)"
DESTS=("$HOME/.claude/skills" "$HOME/.agents/skills")

names=()
srcs=()
while IFS= read -r -d '' skill_md; do
  src="$(dirname "$skill_md")"
  names+=("$(basename "$src")")
  srcs+=("$src")
done < <(find "$REPO/skills" -name SKILL.md \
  -not -path '*/node_modules/*' \
  -not -path '*/deprecated/*' \
  -not -path "$REPO/skills/draft/*" -print0)

if [ ${#names[@]} -eq 0 ]; then
  echo "no skills found under $REPO/skills" >&2
  exit 1
fi

for DEST in "${DESTS[@]}"; do
  # A $DEST that is itself a symlink into this repo would make us write the
  # per-skill links back into the repo's own tree. Bail rather than pollute it.
  if [ -L "$DEST" ]; then
    resolved="$(readlink -f "$DEST")"
    case "$resolved" in
      "$REPO"|"$REPO"/*)
        echo "error: $DEST is a symlink into this repo ($resolved)." >&2
        echo "Remove it (rm \"$DEST\") and re-run." >&2
        exit 1
        ;;
    esac
  fi

  mkdir -p "$DEST"

  for i in "${!names[@]}"; do
    target="$DEST/${names[$i]}"
    # Replace a real directory left by an older copy-based install.
    if [ -e "$target" ] && [ ! -L "$target" ]; then
      rm -rf "$target"
    fi
    ln -sfn "${srcs[$i]}" "$target"
    echo "linked ${names[$i]} -> ${srcs[$i]} ($DEST)"
  done
done

# Subagents. Same guard as above: never write links back into this repo.
AGENT_DEST="$HOME/.claude/agents"
if [ -L "$AGENT_DEST" ]; then
  resolved="$(readlink -f "$AGENT_DEST")"
  case "$resolved" in
    "$REPO"|"$REPO"/*)
      echo "error: $AGENT_DEST is a symlink into this repo ($resolved)." >&2
      echo "Remove it (rm \"$AGENT_DEST\") and re-run." >&2
      exit 1
      ;;
  esac
fi

if [ -d "$REPO/agents" ]; then
  mkdir -p "$AGENT_DEST"
  for agent_md in "$REPO"/agents/*/AGENT.md; do
    [ -e "$agent_md" ] || continue
    name="$(basename "$(dirname "$agent_md")")"
    target="$AGENT_DEST/$name.md"
    # Replace a real file left by an older copy-based install.
    if [ -e "$target" ] && [ ! -L "$target" ]; then
      rm -f "$target"
    fi
    ln -sfn "$agent_md" "$target"
    echo "linked agent $name -> $agent_md ($AGENT_DEST)"
  done
fi
