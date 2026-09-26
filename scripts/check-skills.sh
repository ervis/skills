#!/usr/bin/env bash
set -euo pipefail

# Validates the repo before it ships:
#   - every SKILL.md has name + description frontmatter
#   - the frontmatter name matches its directory name (harnesses key off the
#     directory, so a mismatch installs a skill under a name nobody expects)

REPO="$(cd "$(dirname "$0")/.." && pwd)"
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

done < <(find skills -name SKILL.md -not -path '*/node_modules/*' \
  -not -path 'skills/draft/*' | sort)

if [ "$fail" -eq 0 ]; then
  echo "ok: all skills valid"
fi
exit "$fail"
