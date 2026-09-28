#!/usr/bin/env bash
set -euo pipefail

# Bumps "version" in package.json. Run this before ./scripts/release.sh, which
# refuses to publish a version already on npm.
#
#   ./scripts/bump-version.sh                # 1.2.3 -> 1.2.4 (defaults to patch)
#   ./scripts/bump-version.sh --major        # 1.2.3 -> 2.0.0
#   ./scripts/bump-version.sh --minor        # 1.2.3 -> 1.3.0
#   ./scripts/bump-version.sh --patch        # 1.2.3 -> 1.2.4
#   ./scripts/bump-version.sh --set 2.1.0-rc.1

REPO="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO"

usage() {
  cat <<EOF
Usage: $(basename "$0") [--major | --minor | --patch | --set <version>]

Bumps the "version" field in package.json. Defaults to --patch when no
option is given.

Options:
  --major        Bump the major version, reset minor and patch to 0
  --minor        Bump the minor version, reset patch to 0
  --patch        Bump the patch version (default)
  --set <version>  Set the version explicitly (must be valid semver)
  -h, --help     Show this help
EOF
}

mode="patch"
explicit=""
case "${1:-}" in
  --major|--minor|--patch) mode="${1#--}" ;;
  --set)
    [ $# -ge 2 ] || { echo "error: --set needs a version" >&2; exit 1; }
    explicit="$2"
    ;;
  -h|--help) usage; exit 0 ;;
  "") ;;
  *) echo "error: unknown option: $1" >&2; usage >&2; exit 1 ;;
esac

current="$(node -p 'require("./package.json").version')"

if [ -n "$explicit" ]; then
  echo "$explicit" | grep -qE '^[0-9]+\.[0-9]+\.[0-9]+(-[0-9A-Za-z.-]+)?(\+[0-9A-Za-z.-]+)?$' \
    || { echo "error: '$explicit' is not a valid semver version" >&2; exit 1; }
  new="$explicit"
else
  IFS='.' read -r major minor patch <<< "$current"
  case "$mode" in
    major) new="$((major + 1)).0.0" ;;
    minor) new="$major.$((minor + 1)).0" ;;
    patch) new="$major.$minor.$((patch + 1))" ;;
  esac
fi

node -e '
  const fs = require("fs");
  const path = "package.json";
  const pkg = JSON.parse(fs.readFileSync(path, "utf8"));
  pkg.version = process.argv[1];
  fs.writeFileSync(path, JSON.stringify(pkg, null, 2) + "\n");
' "$new"

echo "bumped version: $current -> $new"
