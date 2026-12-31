#!/usr/bin/env bash
# Films the pack in Fatal Contact on a GPU box (tools/media_shot.gd). Copy both files into a Fatal Contact checkout's
# tools/, link this pack at its addons/fc_weapons_ww2, then there: heavy -- tools/media_shot.sh --out screenshots/media
set -euo pipefail
cd "$(dirname "$0")/.."
xvfb-run -a -s "-screen 0 960x540x24" timeout 2400 godot --path . --resolution 960x540 --fixed-fps 30 \
  --script tools/media_shot.gd -- "$@" 2>&1 | grep -E '^MEDIA|WEAPON_LAB|SCRIPT ERROR|Using Device|ERROR: .*(media_shot|ww2|weapon_lab)' 
