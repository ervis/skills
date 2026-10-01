#!/usr/bin/env bash
set -euo pipefail

# Bumps "version" in package.json, commits it on master as "Bump version to
# <version>", tags that commit v<version> and pushes both to origin. Run this
# before ./scripts/release.sh, which refuses to publish a version already on npm.
#
# Runs only on a master that matches origin/master. PRs are squash-merged, so a
# tag made on a feature branch would point at a commit that never lands on
# master. It also refuses uncommitted changes to tracked files, so the bump
# commit holds only package.json.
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

Bumps the "version" field in package.json, commits it on master, tags the
commit v<version> and pushes master and the tag to origin. Must run on a
master that matches origin/master. Defaults to --patch when no option is given.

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

branch="$(git symbolic-ref --quiet --short HEAD || true)"
[ "$branch" = "master" ] \
  || { echo "error: bump only on master (on ${branch:-a detached HEAD}); merge your PR first" >&2; exit 1; }
{ git diff --quiet && git diff --cached --quiet; } \
  || { echo "error: uncommitted changes to tracked files; commit or stash them first" >&2; exit 1; }
git fetch -q origin master \
  || { echo "error: could not fetch master from origin" >&2; exit 1; }
[ "$(git rev-parse HEAD)" = "$(git rev-parse FETCH_HEAD)" ] \
  || { echo "error: master does not match origin/master; pull or push first" >&2; exit 1; }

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

tag="v$new"
if git rev-parse -q --verify "refs/tags/$tag" >/dev/null; then
  echo "error: tag $tag already exists locally" >&2; exit 1
fi
# --exit-code returns 2 when nothing matches; anything else but 0 means origin
# could not be reached, and the push at the end would fail after the commit.
rc=0
git ls-remote --exit-code --tags origin "refs/tags/$tag" >/dev/null || rc=$?
case "$rc" in
  2) ;;
  0) echo "error: tag $tag already exists on origin" >&2; exit 1 ;;
  *) echo "error: could not reach origin to check for tag $tag" >&2; exit 1 ;;
esac

node -e '
  const fs = require("fs");
  const path = "package.json";
  const pkg = JSON.parse(fs.readFileSync(path, "utf8"));
  pkg.version = process.argv[1];
  fs.writeFileSync(path, JSON.stringify(pkg, null, 2) + "\n");
' "$new"

git commit -q -m "Bump version to $new" -- package.json
git tag -a "$tag" -m "$tag"
# --atomic: master and the tag land together or not at all.
git push --atomic origin master "refs/tags/$tag"

echo "bumped version: $current -> $new, pushed master and $tag"
