#!/usr/bin/env bash
# Runs tools/render_shots.gd in an empty project (no import), on a real GPU. See that file.
set -euo pipefail
cd "$(dirname "$0")/.."
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
touch "$d/project.godot"
xvfb-run -a timeout 300 godot --path "$d" --audio-driver Dummy --rendering-driver vulkan --script "$PWD/tools/render_shots.gd" -- "$PWD"
