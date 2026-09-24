#!/usr/bin/env bash
set -euo pipefail

# Publishes @ervis/skills to npmjs.com. Run by the maintainer, after `npm login`
# and after bumping "version" in package.json (npm refuses to republish a
# version). Checks the repo, shows exactly what would ship, then asks before the
# irreversible step.
#
#   ./scripts/release.sh            # check, dry-run pack, confirm, publish
#   ./scripts/release.sh --dry-run  # stop after the dry-run pack

REPO="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO"

dry=0
case "${1:-}" in
  "") ;;
  --dry-run) dry=1 ;;
  *) echo "usage: $0 [--dry-run]" >&2; exit 2 ;;
esac

./scripts/check-skills.sh
npm pack --dry-run

if [ "$dry" -eq 1 ]; then
  echo "dry run only: nothing published"
  exit 0
fi

name="$(node -p 'require("./package.json").name')"
version="$(node -p 'require("./package.json").version')"
printf 'Publish %s@%s to npm? [y/N] ' "$name" "$version"
read -r answer
[ "$answer" = "y" ] || { echo "aborted"; exit 1; }

npm publish
