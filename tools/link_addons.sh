#!/usr/bin/env bash
# Links the addons this pack needs from the sibling checkouts into addons/ (gitignored). Run once per worktree.
#   tools/link_addons.sh [projects dir]      default: the first parent folder that holds fc-weapons
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
root=${1:-}
if [ -z "$root" ]; then
	root=$PWD
	while [ "$root" != / ] && [ ! -d "$root/fc-weapons/addons" ]; do root=$(dirname "$root"); done
fi
[ -d "$root/fc-weapons/addons" ] || { echo "link_addons: no fc-weapons checkout above $PWD; pass the projects folder" >&2; exit 1; }
sed -n 's#^/addons/##p' .gitignore | while read -r name; do
	repo=${name//_/-}
	[ "$name" = godot-sqlite ] && repo=gs-sql
	[ -d "$root/$repo/addons/$name" ] || { echo "missing: $root/$repo/addons/$name" >&2; continue; }
	ln -sfn "$root/$repo/addons/$name" "addons/$name"
done
