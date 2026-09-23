#!/usr/bin/env bash
set -euo pipefail

# Validates the repo before it ships:
#   - every SKILL.md has name + description frontmatter
#   - the frontmatter name matches its directory name (harnesses key off the
#     directory, so a mismatch installs a skill under a name nobody expects)
#   - marketplace.json is valid JSON and lists the plugin the README installs
#   - every non-deprecated skill is listed in .claude-plugin/plugin.json, and
#     every path listed there exists (a stale entry breaks plugin install)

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

  case "$dir" in
    */deprecated/*) ;;
    *)
      grep -q "\"\./$dir\"" .claude-plugin/plugin.json \
        || { echo "FAIL $dir: not listed in .claude-plugin/plugin.json"; fail=1; }
      ;;
  esac
done < <(find skills -name SKILL.md -not -path '*/node_modules/*' | sort)

# Reverse direction: every path the manifest claims must actually be there.
while IFS= read -r p; do
  [ -f "$p/SKILL.md" ] || { echo "FAIL plugin.json lists '$p' but $p/SKILL.md is missing"; fail=1; }
done < <(sed -n 's|.*"\./\(skills/[^"]*\)".*|\1|p' .claude-plugin/plugin.json)

# The README installs `ervis@ervis`: plugin `ervis` from marketplace `ervis`.
# If either name drifts, `/plugin install` fails for everyone.
python3 - <<'PY' || fail=1
import json, sys
ok = True
try:
    m = json.load(open(".claude-plugin/marketplace.json"))
    p = json.load(open(".claude-plugin/plugin.json"))
except (OSError, ValueError) as e:
    print(f"FAIL manifest missing or not valid JSON: {e}"); sys.exit(1)
if m.get("name") != "ervis":
    print("FAIL marketplace.json: name is not 'ervis'"); ok = False
if p.get("name") not in [x.get("name") for x in m.get("plugins", [])]:
    print(f"FAIL marketplace.json: does not list plugin '{p.get('name')}'"); ok = False
sys.exit(0 if ok else 1)
PY

# plugin.json and package.json versions drift apart easily and silently.
pv="$(sed -n 's/.*"version": *"\([^"]*\)".*/\1/p' .claude-plugin/plugin.json | head -1)"
kv="$(sed -n 's/.*"version": *"\([^"]*\)".*/\1/p' package.json | head -1)"
[ "$pv" = "$kv" ] || { echo "FAIL version mismatch: plugin.json $pv != package.json $kv"; fail=1; }

if [ "$fail" -eq 0 ]; then
  echo "ok: all skills valid and in sync"
fi
exit "$fail"
