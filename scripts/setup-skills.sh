#!/usr/bin/env bash
set -euo pipefail

# Installs Matt Pocock's skills and this repo's skills for one or more
# harnesses, with the npm installers:
#   Matt Pocock's skills - `npx skills add mattpocock/skills`
#   ervis skills         - this repo's bin/install.js (the @ervis/skills
#                          installer, run from the checkout)
#
# Without --force, a skill that is already there is left alone. With --force,
# every skill is installed again over what is there.
#
# Matt's skills are also published as the Claude Code plugin
# mattpocock-skills. The plugin and the npm copies would load the same skills
# twice, so --agent=claude uninstalls the plugin first.

REPO="$(cd "$(dirname "$0")/.." && pwd)"
MATT_REPO="mattpocock/skills"
MATT_MANIFEST_URL="https://raw.githubusercontent.com/mattpocock/skills/main/.claude-plugin/plugin.json"
MATT_PLUGIN="mattpocock-skills@claude-plugins-official"

usage() {
  cat <<EOF
Usage: $(basename "$0") [--agent=<agents>] [--force]

Installs Matt Pocock's skills and the ervis skills with npm.

Options:
  --agent=<agents>  Comma-separated list of agents (default: claude)
                      claude           ~/.claude/skills and ~/.claude/agents
                                       (Claude Code)
                      codex, chatgpt   ~/.agents/skills (Codex)
  --force           Install again over skills that are already there
  -h, --help        Show this help
EOF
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

# Each harness: "<skills CLI agent name> <skill directory>".
# The ervis installer also installs its Claude Code subagents for claude.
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
harnesses=()
$claude && harnesses+=("claude-code $HOME/.claude/skills")
$codex && harnesses+=("codex $HOME/.agents/skills")

if [ ${#harnesses[@]} -eq 0 ]; then
  echo "error: --agent needs at least one agent" >&2
  exit 1
fi

for cmd in node npx curl; do
  command -v "$cmd" >/dev/null || { echo "error: $cmd not found" >&2; exit 1; }
done

# Remove the Matt Pocock plugin, so the skills do not load twice in Claude Code.
if $claude && command -v claude >/dev/null && claude plugin list 2>/dev/null | grep -q "$MATT_PLUGIN"; then
  echo "uninstalling plugin $MATT_PLUGIN"
  claude plugin uninstall "$MATT_PLUGIN"
fi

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

for harness in "${harnesses[@]}"; do
  agent="${harness%% *}"
  dest="${harness#* }"
  echo "== $agent: $dest"
  mkdir -p "$dest"

  # Matt Pocock's skills.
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
    npx -y skills@latest add "$MATT_REPO" --global --agent "$agent" "${skill_args[@]}" --yes
  fi

  # ervis skills. The installer skips skills it did not install, and updates
  # its own copies. --force also replaces the others.
  ervis_args=(--target "$dest")
  [ "$agent" = claude-code ] && ervis_args+=(--agents-target "$HOME/.claude/agents")
  $force && ervis_args+=(--force)
  node "$REPO/bin/install.js" "${ervis_args[@]}"
done

echo "done. Start a new agent session to load the skills."
