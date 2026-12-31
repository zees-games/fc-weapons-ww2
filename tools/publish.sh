#!/usr/bin/env bash
# Publishes addons/fc_weapons_ww2 as the Workshop pack fc-weapons-ww2, which Fatal Contact players subscribe to.
#   GS_SITE=https://tmcdev.net bash tools/publish.sh VERSION --lock /path/outside/the/repo.json --token-file FILE [--dry-run]
# The pack ships GDScript, so the site offers a version only after its reviewers approve it.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
V=${1:?usage: tools/publish.sh VERSION [publish_pack.sh flags]}; shift
# Every other addon stays out: the game brings its own.
EX=(); for d in "$HERE"/addons/*/; do n="$(basename "$d")"; [ "$n" = fc_weapons_ww2 ] || EX+=(--exclude-dir "$n"); done
EX+=(--exclude-dir assets-src)
# The pages and their media are for the repository, not the pack.
EX+=(--exclude-dir docs --exclude-dir tools --exclude-dir screenshots)
# originals/ is the High textures, published as their own pack (fc-weapons tools/texture_tiers.py --pack).
EX+=(--exclude-dir originals)
"${GS_CLOUD:-$HERE/../gs-cloud}/tools/publish_pack.sh" publish --source "$HERE" --id fc-weapons-ww2 --version "$V" "${EX[@]}" "$@"
