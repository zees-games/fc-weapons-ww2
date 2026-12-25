#!/usr/bin/env python3
"""Builds a weapon's sounds from its recipe, tools/sounds/<id>.json, into addons/fc_weapons_ww2/assets/sounds/<id>/.

The layered shot is made by fc-weapons' tools/make_fire_sounds.py from the CC0 Free Firearm Sound Library, so this pack's guns
sit at the same loudness as the others. Handling clicks and rings are generated here, from no recording.

Recipe: take [library folder, near take, mid take], thump_hz, pitch (second variant), levels [body dB, far dB],
punch (see PUNCH there, optional), handling {reload_out|reload_in|dry|equip: {click, second, ring [Hz...], decay}} (optional).

Needs numpy, scipy, ffmpeg and the library in a gs-audio checkout. Run: python3 tools/make_sounds.py <id> [<id> ...]
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "addons", "fc_weapons_ww2", "assets", "sounds")
MAKER = "tools/make_fire_sounds.py"


def load_maker():
    """fc-weapons' tool in its own namespace, without its last lines, which build every gun it knows."""
    for root in (os.environ.get("FC_WEAPONS", ""), os.path.join(HERE, "..", "..", "fc-weapons"), "/home/gamedev/projects/godot/fc-weapons"):
        path = os.path.join(root, MAKER)
        if root and os.path.isfile(path):
            break
    else:
        sys.exit("no fc-weapons checkout; set FC_WEAPONS")
    source = open(path).read()
    source = source[: source.rindex("\nfor g in sys.argv")]
    space = {"__name__": "make_fire_sounds", "__file__": path}
    exec(compile(source, path, "exec"), space)
    space["OUT"] = OUT
    return space


def handling(space, recipe, seed):
    """A metal part seating: a short burst of filtered noise a click, and ringing partials for sheet steel."""
    rate = space["RATE"]
    n = int(rate * 0.7)
    t = np.arange(n) / rate
    rng = np.random.default_rng(seed)
    y = np.zeros(n)
    for at in [0.0] + ([recipe["second"]] if recipe.get("second") else []):
        k = int(at * rate)
        m = n - k
        s = np.arange(m) / rate
        noise = space["band"](rng.standard_normal(m), 900.0, 6500.0)
        y[k:] += recipe.get("click", 1.0) * noise * np.exp(-s / 0.012)
        y[k:] += 0.5 * np.sin(2 * np.pi * 210.0 * s) * np.exp(-s / 0.018)
    for i, hz in enumerate(recipe.get("ring", [])):
        late = np.maximum(t - 0.02, 0.0)
        y += (t > 0.02) * 0.45 / (i + 1) * np.sin(2 * np.pi * hz * late) * np.exp(-late / (recipe.get("decay", 0.2) / (1 + 0.5 * i)))
    return space["norm"](y)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    space = load_maker()
    for gun in sys.argv[1:]:
        with open(os.path.join(HERE, "sounds", gun + ".json")) as f:
            recipe = json.load(f)
        if "take" in recipe:
            space["GUNS"][gun] = tuple(recipe["take"]) + (recipe.get("thump_hz", 0.0), recipe.get("pitch", 0.96))
            space["LEVELS"][gun] = tuple(recipe.get("levels", (-13.0, -21.0)))
            if "punch" in recipe:
                space["PUNCH"][gun] = tuple(recipe["punch"])
            space["build"](gun)
        folder = os.path.join(OUT, gun)
        os.makedirs(folder, exist_ok=True)
        for i, (stage, part) in enumerate(recipe.get("handling", {}).items()):
            space["L"]["write"](os.path.join(folder, stage + ".ogg"), handling(space, part, 11 + i), -9.0)
            print(gun, stage)


if __name__ == "__main__":
    main()
