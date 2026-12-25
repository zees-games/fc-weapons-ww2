#!/usr/bin/env python3
"""Builds a weapon's sounds from its recipe, tools/sounds/<id>.json, into addons/fc_weapons_ww2/assets/sounds/<id>/.

The layered shot is made by fc-weapons' tools/make_fire_sounds.py from the CC0 Free Firearm Sound Library, so this pack's guns
sit at the same loudness as the others. Handling clicks and rings are generated here, from no recording.

Recipe: take [library folder, near take, mid take], or made "rocket" (that tool's launcher builder); tune (pitches the takes,
so guns sharing a calibre still differ), thump_hz, pitch (second variant), levels [body dB, far dB], punch (see PUNCH there),
handling {reload_out|reload_in|dry|equip|last_shot: {click, second, clicks [[s, gain]...], ring [Hz...], decay}}, use {swing|throw: {...}}.
All but take/made are optional. handling and use are generated, from no recording. The rocket fetches its CC0 motor roar
into WW2_SRC (default /home/gamedev/scratch/ww2-src).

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
    space["SRC"] = os.environ.get("WW2_SRC", "/home/gamedev/scratch/ww2-src")
    return space


def handling(space, recipe, seed):
    """A metal part seating: a short burst of filtered noise a click, and ringing partials for sheet steel."""
    rate = space["RATE"]
    n = int(rate * 0.7)
    t = np.arange(n) / rate
    rng = np.random.default_rng(seed)
    y = np.zeros(n)
    hits = [[0.0, 1.0]] + ([[recipe["second"], 1.0]] if recipe.get("second") else []) + recipe.get("clicks", [])
    for at, gain in hits:
        k = int(at * rate)
        m = n - k
        s = np.arange(m) / rate
        noise = space["band"](rng.standard_normal(m), 900.0, 6500.0)
        y[k:] += gain * recipe.get("click", 1.0) * noise * np.exp(-s / 0.012)
        y[k:] += gain * 0.5 * np.sin(2 * np.pi * 210.0 * s) * np.exp(-s / 0.018)
    for i, hz in enumerate(recipe.get("ring", [])):
        late = np.maximum(t - 0.02, 0.0)
        y += (t > 0.02) * 0.45 / (i + 1) * np.sin(2 * np.pi * hz * late) * np.exp(-late / (recipe.get("decay", 0.2) / (1 + 0.5 * i)))
    return space["norm"](y)


def whoosh(space, part, seed):
    """Something cutting the air: noise whose band follows the speed, rising and falling over [seconds]. For a thrown
    weapon: [pin] a spoon or cap flicked off first (ringing partials), [flame] a lit rag's flutter and crackle after."""
    rate = space["RATE"]
    rng = np.random.default_rng(seed)
    n = int(rate * part.get("seconds", 0.35))
    lo, hi = part.get("band", (250.0, 1400.0))
    mix = np.linspace(0.0, 1.0, n)
    air = rng.standard_normal(n)
    swell = np.sin(np.pi * mix ** 0.7) ** 2
    y = space["norm"](space["band"](air, lo, hi) * (1.0 - swell) + space["band"](air, lo * 2.0, hi * 2.5) * swell) * swell
    y = y + part.get("thud", 0.0) * np.sin(2 * np.pi * 90.0 * mix * n / rate) * swell
    if "flame" in part:
        t = np.arange(n) / rate
        flutter = space["band"](rng.standard_normal(n), 100.0, 900.0) * (1.0 + 0.6 * np.sin(2 * np.pi * 17.0 * t))
        crackle = space["band"](rng.standard_normal(n) * (rng.random(n) < 0.004), 1800.0, 7000.0)
        body = np.minimum(t / 0.08, 1.0) * np.minimum((n / rate - t) / 0.25, 1.0)
        y = y + part["flame"] * (space["norm"](flutter) + 1.4 * space["norm"](crackle)) * body
    if "pin" in part:
        t = np.arange(int(rate * 0.12)) / rate
        tick = space["band"](rng.standard_normal(len(t)), 2000.0, 8000.0) * np.exp(-t / 0.006)
        ring = sum(np.sin(2 * np.pi * hz * t) * np.exp(-t / 0.04) / (i + 1) for i, hz in enumerate(part["pin"]))
        y = np.concatenate([0.7 * space["norm"](tick + 0.5 * ring), y])
    return space["norm"](y)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    space = load_maker()
    for gun in sys.argv[1:]:
        with open(os.path.join(HERE, "sounds", gun + ".json")) as f:
            recipe = json.load(f)
        take = space["take"]
        if "tune" in recipe:
            space["take"] = lambda folder, name, t=take: space["pitched"](t(folder, name), recipe["tune"])
        if "take" in recipe or "made" in recipe:
            if "made" in recipe:
                space["MADE"][gun] = (recipe["made"], recipe.get("pitch", 0.95))
            else:
                space["GUNS"][gun] = tuple(recipe["take"]) + (recipe.get("thump_hz", 0.0), recipe.get("pitch", 0.96))
            space["LEVELS"][gun] = tuple(recipe.get("levels", (-13.0, -21.0)))
            if "punch" in recipe:
                space["PUNCH"][gun] = tuple(recipe["punch"])
            space["build"](gun)
        space["take"] = take
        folder = os.path.join(OUT, gun)
        os.makedirs(folder, exist_ok=True)
        for i, (stage, part) in enumerate(recipe.get("handling", {}).items()):
            space["L"]["write"](os.path.join(folder, stage + ".ogg"), handling(space, part, 11 + i), -9.0)
            print(gun, stage)
        for i, (use, part) in enumerate(recipe.get("use", {}).items()):
            space["L"]["write"](os.path.join(folder, use + ".ogg"), whoosh(space, part, 31 + i), part.get("db", -7.0))
            print(gun, use)


if __name__ == "__main__":
    main()
