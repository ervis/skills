#!/usr/bin/env bash
set -euo pipefail

# Validates the repo before it ships:
#   - every SKILL.md has name + description frontmatter
#   - the frontmatter name matches its directory name (harnesses key off the
#     directory, so a mismatch installs a skill under a name nobody expects)
#   - no SKILL.md still has OLD_INIT_LINE: skills get their settings from the
#     init file through the rule that setup writes (see "Init file" in AGENTS.md)
#   - every subagent the installer publishes has name + description, with the
#     name matching its directory (Claude Code ignores an agent without a name)

REPO="$(cd "$(dirname "$0")/.." && pwd)"
OLD_INIT_LINE='Read `~/.config/ervis-skills/settings.toml` at the start'

cd "$REPO"
fail=0

while IFS= read -r skill_md; do
  dir="$(dirname "$skill_md")"
  base="$(basename "$dir")"

  if ! head -1 "$skill_md" | grep -q '^---$'; then
    echo "FAIL $skill_md: no YAML frontmatter"; fail=1; continue
  fi

  fm="$(sed -n '2,/^---$/p' "$skill_md")"
  name="$(printf '%s' "$fm" | sed -n 's/^name: *//p' | head -1)"
  desc="$(printf '%s' "$fm" | sed -n 's/^description: *//p' | head -1)"

  [ -n "$name" ] || { echo "FAIL $skill_md: missing 'name'"; fail=1; }
  [ -n "$desc" ] || { echo "FAIL $skill_md: missing 'description'"; fail=1; }
  [ "$name" = "$base" ] || { echo "FAIL $skill_md: name '$name' != directory '$base'"; fail=1; }
  if grep -qF "$OLD_INIT_LINE" "$skill_md"; then
    echo "FAIL $skill_md: has the old settings.toml init line, remove it (see \"Init file\" in AGENTS.md)"; fail=1
  fi

done < <(find skills -name SKILL.md -not -path '*/node_modules/*' \
  -not -path 'skills/draft/*' | sort)

# The installer checks the published subagents before it writes anything, so a
# dry run into a throwaway directory is the check.
scratch="$(mktemp -d)"
if ! node bin/install.js --dry-run --target "$scratch" --agents-target "$scratch" >/dev/null; then
  echo "FAIL published subagents (see the error above)"; fail=1
fi
rm -rf "$scratch"

if [ "$fail" -eq 0 ]; then
  echo "ok: all skills and published subagents valid"
fi
exit "$fail"
