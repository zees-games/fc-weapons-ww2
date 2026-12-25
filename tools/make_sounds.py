#!/usr/bin/env python3
"""Builds a weapon's sounds from its recipe, tools/sounds/<id>.json, into addons/fc_weapons_ww2/assets/sounds/<id>/.

The layered shot is made by fc-weapons' tools/make_fire_sounds.py from the CC0 Free Firearm Sound Library, so this pack's guns
sit at the same loudness as the others. Handling clicks and rings are generated here, from no recording.

Recipe: take [library folder, near take, mid take], or made "rocket" (that tool's launcher builder); tune (pitches the takes,
so guns sharing a calibre still differ), thump_hz, pitch (second variant), levels [body dB, far dB], punch (see PUNCH there),
handling {reload_out|reload_in|dry|equip|last_shot|pin_pull: {click, second, clicks [[s, gain]...], ring [Hz...], decay}}, use {swing|throw: {...}},
blast {seconds, boom Hz, decay, glass, whoomp} (three takes), fire {seconds} (a loop), hit {thump, bright, ring},
suppressed true (from the gun's own attack_0). All are optional. handling, use, blast, fire and hit are generated, from no recording. The rocket fetches its CC0 motor roar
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


def blast(space, part, seed):
    """An explosion, or a bottle of petrol breaking: a crack and a falling boom [boom Hz] with rubble after it; [glass]
    partials for a bottle shattering, [whoomp] the fuel catching."""
    rate = space["RATE"]
    rng = np.random.default_rng(seed)
    n = int(rate * part.get("seconds", 2.0))
    t = np.arange(n) / rate
    y = np.zeros(n)
    if "boom" in part:
        hz = part["boom"] * rng.uniform(0.92, 1.08)
        crack = space["band"](rng.standard_normal(n), 500.0, 7000.0) * np.exp(-t / 0.03)
        body = space["norm"](space["band"](rng.standard_normal(n), 30.0, 420.0)) * np.exp(-t / part.get("decay", 0.45))
        sweep = np.sin(2 * np.pi * hz * 0.4 * (1.0 - np.exp(-t / 0.4))) * np.exp(-t / 0.35)
        rubble = space["band"](rng.standard_normal(n) * (rng.random(n) < 0.002), 700.0, 5000.0)
        rubble = space["norm"](rubble) * np.exp(-np.maximum(t - 0.3, 0.0) / 0.5) * (t > 0.15)
        y += 1.2 * space["norm"](crack) + 1.6 * body + 1.1 * sweep + 0.25 * rubble
    if "glass" in part:
        for at in [0.0] + sorted(rng.uniform(0.01, 0.22, 14)):
            k = int(at * rate)
            s = t[: n - k]
            hz = rng.uniform(2200.0, 9000.0)
            y[k:] += (1.0 if at == 0.0 else rng.uniform(0.15, 0.5)) * np.sin(2 * np.pi * hz * s) * np.exp(-s / rng.uniform(0.008, 0.05))
        y += space["norm"](space["band"](rng.standard_normal(n), 3000.0, 10000.0)) * np.exp(-t / 0.05)
    if "whoomp" in part:
        swell = np.minimum(t / 0.25, 1.0) * np.exp(-np.maximum(t - 0.25, 0.0) / 0.5)
        y += part["whoomp"] * space["norm"](space["band"](rng.standard_normal(n), 60.0, 1100.0)) * swell
    y *= np.minimum((n / rate - t) / 0.1, 1.0)
    return space["norm"](y)


def fire(space, part, seed):
    """Petrol burning on the ground, as a seamless loop: a low roar and crackle, the end folded back over the start."""
    rate = space["RATE"]
    rng = np.random.default_rng(seed)
    n = int(rate * part.get("seconds", 4.0))
    fold = int(rate * 0.5)
    roar = space["norm"](space["band"](rng.standard_normal(n + fold), 80.0, 700.0))
    crackle = space["band"](rng.standard_normal(n + fold) * (rng.random(n + fold) < 0.0012), 1200.0, 7000.0)
    y = 0.6 * roar + 0.9 * space["norm"](crackle)
    mix = np.linspace(0.0, 1.0, fold)
    y[:fold] = y[:fold] * np.sqrt(mix) + y[n : n + fold] * np.sqrt(1.0 - mix)
    return space["norm"](y[:n])


def impact(space, part, seed):
    """A blade or spade landing on a body: a dull slap over a low thump; [ring] partials where steel sounds with it."""
    rate = space["RATE"]
    rng = np.random.default_rng(seed)
    n = int(rate * 0.35)
    t = np.arange(n) / rate
    slap = space["norm"](space["band"](rng.standard_normal(n), 200.0, part.get("bright", 2200.0))) * np.exp(-t / 0.025)
    y = slap + 0.9 * np.sin(2 * np.pi * part.get("thump", 110.0) * t) * np.exp(-t / 0.05)
    for i, hz in enumerate(part.get("ring", [])):
        y += 0.35 / (i + 1) * np.sin(2 * np.pi * hz * t) * np.exp(-t / 0.09)
    return space["norm"](y)


def suppressed(space, gun, seed):
    """The gun's own near shot (attack_0) with the top taken off and a gas hiss after it: what a fitted suppressor leaves."""
    import subprocess

    rate = space["RATE"]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(OUT, gun, "attack_0.ogg"), "-f", "f32le", "-ac", "1", "-ar", str(rate), "-"], check=True, capture_output=True).stdout
    shot = np.frombuffer(raw, dtype=np.float32).astype(float)
    n = max(len(shot), int(rate * 0.25))
    y = np.zeros(n)
    y[: len(shot)] = space["band"](shot, 90.0, 1500.0)
    t = np.arange(n) / rate
    y = space["norm"](y) * np.exp(-t / 0.09)
    y += 0.25 * space["norm"](space["band"](np.random.default_rng(seed).standard_normal(n), 1500.0, 6000.0)) * np.exp(-t / 0.05)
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
        for i in range(3 if "blast" in recipe else 0):
            space["L"]["write"](os.path.join(folder, "blast_%d.ogg" % i), blast(space, recipe["blast"], 51 + i), recipe["blast"].get("db", -3.0))
            print(gun, "blast", i)
        if "fire" in recipe:
            space["L"]["write"](os.path.join(folder, "fire.ogg"), fire(space, recipe["fire"], 61), -12.0)
            print(gun, "fire")
        if "hit" in recipe:
            space["L"]["write"](os.path.join(folder, "hit.ogg"), impact(space, recipe["hit"], 71), -6.0)
            print(gun, "hit")
        if recipe.get("suppressed"):
            space["L"]["write"](os.path.join(folder, "suppressed.ogg"), suppressed(space, gun, 81), -9.0)
            print(gun, "suppressed")


if __name__ == "__main__":
    main()
