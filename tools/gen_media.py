#!/usr/bin/env python3
"""Builds docs/media/ and docs/specs.json from a tools/media_shot.sh run.

    python3 tools/gen_media.py --frames <out dir> [--frames <more>] --log <media_shot output>

A later --frames dir wins over an earlier one for the same clip. SKIP (with its reason, shown on the weapon's page)
lives in tools/media_skip.py. Then run tools/build_tables.py for the pages.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from media_skip import skipped  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MEDIA = ROOT / "docs" / "media"
CLIPS = {"fp_draw": "draw", "fp_fire": "fire", "fp_ads": "aim", "fp_reload_empty": "reload", "fp_inspect": "inspect"}
LIMIT = 200_000
SIZES = ((360, 15), (360, 10), (320, 10), (288, 8), (240, 8), (240, 6), (200, 5), (180, 5))
# The first saved frames of a draw still show the weapon being put away.
DRAW_SKIP = 7
# Guns sit low and right; blades and throwables reach the top of the frame and are never cropped.
CROP = "crop=533:300:107:60,"
SPEC_KEYS = ("display_name", "slot", "magazine", "reserve", "reserve_max", "reload_ticks", "reload_start_ticks",
             "reload_per_round", "deploy_ticks", "holster_ticks", "use_interval_ticks", "weight", "ammo_type",
             "fire_mode", "fire_modes", "authored_tick_rate")
TUNING_KEYS = ("damage", "max_range", "spread", "spread_moving", "spread_crouched", "spread_airborne", "bloom", "bloom_max",
               "recoil_pitch", "recoil_yaw", "muzzle_velocity", "speed", "splash_damage", "splash_radius", "pellets",
               "penetration", "falloff_start", "falloff_min")


def gif(folder, out, crop, start):
    for width, fps in SIZES:
        chain = (f"trim=start_frame={start},setpts=PTS-STARTPTS,{crop}fps={fps},scale={width}:-2:flags=lanczos,split[a][b];"
                 "[a]palettegen=max_colors=80:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "15", "-pattern_type", "glob", "-i",
                        f"{folder}/*.png", "-vf", chain, "-loop", "0", "-final_delay", "80", str(out)], check=True)
        if out.stat().st_size <= LIMIT:
            return


def still(frame, out):
    subprocess.run(["magick", str(frame), "-strip", "-quality", "85", "-define", "webp:method=6", str(out)], check=True)


def specs(log):
    line = next(l for l in Path(log).read_text(errors="replace").splitlines() if l.startswith("MEDIA_SPECS "))
    out = {}
    for wid, d in sorted(json.loads(line.split(" ", 1)[1])["weapons"].items()):
        out[wid] = {k: d[k] for k in SPEC_KEYS}
        out[wid]["tuning"] = {k: d["tuning"][k] for k in TUNING_KEYS}
        out[wid]["params"] = {k: d["params"][k] for k in ("fuse_ticks", "effect_radius", "arc_degrees") if k in d["params"]}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", action="append", required=True)
    ap.add_argument("--log", required=True)
    args = ap.parse_args()
    table = specs(args.log)
    (ROOT / "docs" / "specs.json").write_text(json.dumps(table, indent="\t", sort_keys=True) + "\n")
    for wid, spec in table.items():
        clips = {}
        for folder in args.frames:
            for d in (Path(folder) / wid / "_frames").glob("fp_*"):
                if d.name in CLIPS and (found := sorted(d.glob("*.png"))):
                    clips[CLIPS[d.name]] = found
        target = MEDIA / wid
        for old in target.glob("*"):
            old.unlink()
        target.mkdir(parents=True, exist_ok=True)
        crop = "" if spec["slot"] in (1, 4) else CROP
        for name, frames in clips.items():
            if not skipped(wid, name):
                gif(frames[0].parent, target / f"{name}.gif", crop, DRAW_SKIP if name == "draw" else 0)
        for name, clip, at in (("ready", "fire", 0.0), ("turned", "inspect", 0.4)):
            if clip in clips and not skipped(wid, name):
                still(clips[clip][int(len(clips[clip]) * at)], target / f"{name}.webp")
        if not any(target.iterdir()):
            target.rmdir()
        print(wid, sorted(p.name for p in target.glob("*")))
    (ROOT / "docs" / ".gdignore").write_text("")


if __name__ == "__main__":
    main()
