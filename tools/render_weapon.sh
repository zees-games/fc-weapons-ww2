#!/usr/bin/env bash
# Sheets of this pack's weapons, bare and with each accessory: bash tools/render_weapon.sh <out_dir under the project> [weapon id...]
# <id>-fp.png: rows bare then each accessory; columns hip, aimed, aimed centre at 1080p, reload at 15, 35, 55 and 80 %.
# <id>-last.png: a gun with a bolt: at rest, a shot at 1, 2 and 12 frames, the emptying shot at 0.05, 0.12, 0.25 and 1 s, the reload from empty at 40, 60, 75 and 95 %.
# <id>-action.png: the same moments seen from the right of the action, where the bolt shows.
# <id>-held.png: a figure holds it; same rows; columns right, left, above, whole figure.
set -euo pipefail
cd "$(dirname "$0")/.."
xvfb-run -a -s "-screen 0 1600x900x24" timeout 1200 godot --path . --resolution 800x450 --script tools/render_weapon.gd -- "$@" 2>&1 | grep -E "RESULT|ERROR|SCRIPT|Parse" | head -60
