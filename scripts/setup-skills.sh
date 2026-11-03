#!/usr/bin/env bash
set -euo pipefail

# Installs Matt Pocock's skills, poteto's pstack, and this repo's skills for
# one or more harnesses:
#   Claude Code - Matt's skills and pstack as Claude Code plugins, from their
#                 marketplaces. The plugin prefixes (mattpocock-skills:,
#                 pstack:) keep their skills apart, so tdd and teach, which
#                 both sets have, do not clash.
#   Codex       - Codex has no plugins. Matt's skills come from npm
#                 (`npx skills add mattpocock/skills`). pstack ships only for
#                 Claude Code, so Codex gets none.
#   ervis skills - this repo's bin/install.js (the @ervis/skills installer,
#                 run from the checkout), for every harness.
#
# Without --force, what is already there is left alone. With --force, the
# plugins are updated and the skills are installed again over what is there.
#
# Earlier versions of this script installed Matt's skills into
# ~/.claude/skills with npm. A plugin next to those copies would load the same
# skills twice, so --agent=claude removes the npm copies that came from
# mattpocock/skills (per the skills lock file), and nothing else.

REPO="$(cd "$(dirname "$0")/.." && pwd)"
MATT_REPO="mattpocock/skills"
MATT_MANIFEST_URL="https://raw.githubusercontent.com/mattpocock/skills/main/.claude-plugin/plugin.json"
MATT_MARKETPLACE="anthropics/claude-plugins-official"
MATT_PLUGIN="mattpocock-skills@claude-plugins-official"
PSTACK_MARKETPLACE="cursor/plugins"
PSTACK_PLUGIN="pstack@cursor-plugins"
SKILL_LOCK="$HOME/.agents/.skill-lock.json"

usage() {
  cat <<USAGE
Usage: $(basename "$0") [--agent=<agents>] [--force]

Installs Matt Pocock's skills, pstack, and the ervis skills.

Options:
  --agent=<agents>  Comma-separated list of agents (default: claude)
                      claude           Matt's skills and pstack as plugins,
                                       ervis skills in ~/.claude/skills and
                                       ~/.claude/agents (Claude Code)
                      codex, chatgpt   Matt's skills and ervis skills in
                                       ~/.agents/skills (Codex)
  --force           Update the plugins, install the skills again over what
                    is there
  -h, --help        Show this help
USAGE
}

agents="claude"
force=false
for arg in "$@"; do
  case "$arg" in
    --agent=*) agents="${arg#--agent=}" ;;
    --force) force=true ;;
    -h|--help) usage; exit 0 ;;
    *) echo "error: unknown option: $arg" >&2; usage >&2; exit 1 ;;
  esac
done

claude=false
codex=false
IFS=',' read -r -a agent_list <<< "$agents"
for a in "${agent_list[@]}"; do
  case "$a" in
    claude) claude=true ;;
    codex|chatgpt) codex=true ;;
    *) echo "error: unknown agent: '$a' (use claude, codex, or chatgpt)" >&2; exit 1 ;;
  esac
done
if ! $claude && ! $codex; then
  echo "error: --agent needs at least one agent" >&2
  exit 1
fi

for cmd in node npx; do
  command -v "$cmd" >/dev/null || { echo "error: $cmd not found" >&2; exit 1; }
done
if $claude; then
  command -v claude >/dev/null || { echo "error: claude not found (needed for the Claude Code plugins)" >&2; exit 1; }
fi
if $codex; then
  command -v curl >/dev/null || { echo "error: curl not found" >&2; exit 1; }
fi

ervis_install() { # <skills dir> [extra installer args...]
  local dest="$1"; shift
  local args=(--target "$dest" "$@")
  $force && args+=(--force)
  node "$REPO/bin/install.js" "${args[@]}"
}

if $claude; then
  echo "== claude-code"

  # Matt's skills that npm installed for Claude Code, per the skills lock.
  if [ -f "$SKILL_LOCK" ]; then
    npm_matt="$(node -e '
      const lock = require(process.argv[1]);
      for (const [name, v] of Object.entries(lock.skills || {}))
        if (v.source === process.argv[2]) console.log(name);
    ' "$SKILL_LOCK" "$MATT_REPO")"
    old=()
    while IFS= read -r name; do
      [ -n "$name" ] && [ -e "$HOME/.claude/skills/$name" ] && old+=("$name")
    done <<< "$npm_matt"
    if [ ${#old[@]} -gt 0 ]; then
      echo "removing npm copies of Matt's skills from Claude Code: ${old[*]}"
      npx -y skills@latest remove --global --agent claude-code --yes "${old[@]}"
    fi
  fi

  marketplaces="$(claude plugin marketplace list 2>/dev/null)"
  plugins="$(claude plugin list 2>/dev/null)"
  for entry in "$MATT_MARKETPLACE $MATT_PLUGIN" "$PSTACK_MARKETPLACE $PSTACK_PLUGIN"; do
    src="${entry%% *}"
    plugin="${entry#* }"
    marketplace="${plugin#*@}"
    if ! grep -q "$marketplace" <<< "$marketplaces"; then
      echo "adding marketplace $src"
      claude plugin marketplace add "$src"
    fi
    if ! grep -q "$plugin" <<< "$plugins"; then
      echo "installing plugin $plugin"
      claude plugin install "$plugin"
    elif $force; then
      echo "updating plugin $plugin"
      claude plugin update "$plugin"
    else
      echo "skipped $plugin (already installed)"
    fi
  done

  ervis_install "$HOME/.claude/skills" --agents-target "$HOME/.claude/agents"
fi

if $codex; then
  dest="$HOME/.agents/skills"
  echo "== codex: $dest"
  echo "skipped pstack (it ships only for Claude Code)"
  mkdir -p "$dest"

  # The plugin manifest is the list of Matt's published skills; the rest of his
  # repo is drafts and personal tools.
  matt_skills="$(curl -fsSL "$MATT_MANIFEST_URL" | node -e '
    let s = "";
    process.stdin.on("data", (d) => (s += d)).on("end", () => {
      for (const p of JSON.parse(s).skills) console.log(p.split("/").pop());
    });
  ')"
  if [ -z "$matt_skills" ]; then
    echo "error: no skills found in $MATT_MANIFEST_URL" >&2
    exit 1
  fi

  to_install=()
  while IFS= read -r name; do
    if $force || { [ ! -e "$dest/$name" ] && [ ! -L "$dest/$name" ]; }; then
      to_install+=("$name")
    else
      echo "skipped $name (already in $dest)"
    fi
  done <<< "$matt_skills"
  if [ ${#to_install[@]} -gt 0 ]; then
    skill_args=()
    for name in "${to_install[@]}"; do skill_args+=(--skill "$name"); done
    echo "installing Matt Pocock's skills: ${to_install[*]}"
    npx -y skills@latest add "$MATT_REPO" --global --agent codex "${skill_args[@]}" --yes
  fi

  ervis_install "$dest"
fi

echo "done. Start a new agent session to load the skills."
