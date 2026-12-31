#!/usr/bin/env python3
"""Writes the pack's shared tables from the per-weapon files, so nobody edits (or merges) a table by hand.

    python3 tools/build_tables.py           write them
    python3 tools/build_tables.py --check   exit 1 if one is stale or a row is wrong (the pre-push gate and CI)

Reads    addons/fc_weapons_ww2/{weapons,attachments}/<id>.gd (const ROW) and credits/<id>.json
Writes   addons/fc_weapons_ww2/ww2_index.gd, provides.json, groups.json, licence.json, CREDITS.md and the
         weapon list in README.md (between the `weapons` comment markers)
After a rebase with a conflict in one of the written files: take either side, then run this again.
"""
import hashlib
import json
import re
import sys

sys.dont_write_bytecode = True
from media_skip import skipped  # noqa: E402
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADDON = "addons/fc_weapons_ww2"
PACK = ROOT / ADDON
TITLE = "WW2 Weapons"
CATEGORIES = ("melee", "sidearm", "primary", "heavy", "thrown")
CATEGORY_NAMES = {"sidearm": "Sidearms"}
MOUNTS = ("optic", "muzzle", "magazine", "bayonet", "bipod")
LICENCES = {
    "CC0-1.0": "https://creativecommons.org/publicdomain/zero/1.0/",
    "CC-BY-3.0": "https://creativecommons.org/licenses/by/3.0/",
    "CC-BY-4.0": "https://creativecommons.org/licenses/by/4.0/",
    "CC-BY-SA-3.0": "https://creativecommons.org/licenses/by-sa/3.0/",
    "CC-BY-SA-4.0": "https://creativecommons.org/licenses/by-sa/4.0/",
    "MIT": "https://opensource.org/license/mit",
    "public-domain": "https://creativecommons.org/publicdomain/mark/1.0/",
}
WEAPON_KEYS = {
    "id", "name", "category", "base", "fire", "modes", "rpm", "damage", "range", "spread", "bloom", "recoil", "magazine",
    "reserve", "reserve_max", "reload", "reload_start", "per_round", "deploy", "holster", "kg", "ammo", "tags", "mounts",
    "tuning", "def", "params", "sound", "art",
}
ATTACHMENT_KEYS = {
    "id", "name", "description", "mount", "weapons", "model", "aim", "zoom", "hides", "scale", "add", "params", "tags_added",
    "blocks",
}
CREDIT_KEYS = {"part", "title", "author", "licence", "url"}
TOKEN = re.compile(r'\s+|#[^\n]*|&?"((?:[^"\\]|\\.)*)"|(-?(?:\d+\.?\d*|\.\d+)(?:e-?\d+)?)|(Vector[234]|Color)\(|([{}\[\]():,])|(true|false|null)\b')


class Problem(Exception):
    pass


def tokens(text, where):
    at = 0
    while at < len(text):
        m = TOKEN.match(text, at)
        if not m:
            raise Problem(f"{where}: ROW may hold only literals, not {text[at:at + 30]!r}")
        at = m.end()
        if m.group(1) is not None:
            yield "value", m.group(1)
        elif m.group(2) is not None:
            yield "value", float(m.group(2)) if re.search(r"[.e]", m.group(2)) else int(m.group(2))
        elif m.group(3):
            yield "mark", "("
        elif m.group(4):
            yield "mark", m.group(4)
        elif m.group(5):
            yield "value", {"true": True, "false": False}.get(m.group(5))


def parse(stream):
    """One literal: a dictionary, an array, a Vector (as a list) or a scalar; returns ("end", mark) on a closing mark."""
    kind, value = next(stream)
    if kind == "value":
        return value
    if value == "{":
        out = {}
        while (key := parse(stream)) != ("end", "}"):
            if key == ("end", ","):
                continue
            if next(stream) != ("mark", ":"):
                raise Problem(f"expected ':' after {key!r}")
            out[key] = parse(stream)
        return out
    if value in "[(":
        close = {"[": "]", "(": ")"}[value]
        out = []
        while (item := parse(stream)) != ("end", close):
            if item != ("end", ","):
                out.append(item)
        return out
    return ("end", value)


def read_row(path):
    where = path.relative_to(ROOT)
    m = re.search(r"^const ROW := (?=\{)", path.read_text(), re.M)
    if not m:
        raise Problem(f"{where}: no `const ROW := {{`")
    body = path.read_text()[m.end():]
    end = re.search(r"^\}", body, re.M)
    if not end:
        raise Problem(f"{where}: ROW does not close with `}}` at the start of a line")
    row = parse(tokens(body[:end.end()], where))
    if row.get("id") != path.stem:
        raise Problem(f"{where}: id {row.get('id')!r} is not the file's name")
    if not path.stem.startswith("ww2_"):
        raise Problem(f"{where}: ids start with ww2_")
    return row


def rows(folder):
    return {p.stem: read_row(p) for p in sorted((PACK / folder).glob("*.gd"))}


def check_weapons(weapons):
    for wid, row in weapons.items():
        yield from (f"{wid}: unknown key {k!r}" for k in sorted(set(row) - WEAPON_KEYS))
        yield from (f"{wid}: needs {k!r}" for k in ("name", "category", "base", "kg", "sound") if k not in row)
        if row.get("category") not in CATEGORIES:
            yield f"{wid}: category is one of {', '.join(CATEGORIES)}"
        yield from (f"{wid}: mount {m!r} is not one of {', '.join(MOUNTS)}" for m in row.get("mounts", []) if m not in MOUNTS)
        if "model" not in row.get("art", {}) and not (PACK / f"assets/models/{wid}.glb").is_file():
            yield f"{wid}: no assets/models/{wid}.glb"


def check_attachments(attachments, weapons):
    for aid, row in attachments.items():
        yield from (f"{aid}: unknown key {k!r}" for k in sorted(set(row) - ATTACHMENT_KEYS))
        yield from (f"{aid}: needs {k!r}" for k in ("name", "mount", "weapons") if not row.get(k))
        for wid in row.get("weapons", []):
            if wid not in weapons:
                yield f"{aid}: fits {wid}, which is not in the pack"
            elif row.get("mount") not in weapons[wid].get("mounts", []):
                yield f"{aid}: {wid} has no {row.get('mount')!r} mount"
        if "model" not in row and not (PACK / f"assets/models/{aid}.glb").is_file():
            yield f"{aid}: no assets/models/{aid}.glb"


def read_credits(ids):
    out = {}
    for path in sorted((PACK / "credits").glob("*.json")):
        if path.stem not in ids:
            raise Problem(f"credits/{path.name}: no weapon or attachment of that id")
        out[path.stem] = json.loads(path.read_text())
    return out


def check_credits(credits, ids):
    yield from (f"{i}: no credits/{i}.json" for i in ids if i not in credits)
    for cid, entries in credits.items():
        for e in entries:
            if missing := CREDIT_KEYS - set(e):
                yield f"credits/{cid}.json: a row needs {', '.join(sorted(missing))}"
            elif e["licence"] not in LICENCES:
                yield f"credits/{cid}.json: licence {e['licence']!r} is not allowed ({', '.join(LICENCES)})"
        if not any(e.get("part") == "model" for e in entries):
            yield f"credits/{cid}.json: no row with part \"model\""


def index_gd(weapons, attachments, credits):
    def table(name, folder, ids):
        lines = [f'\t&"{i}": preload("{folder}/{i}.gd"),' for i in ids]
        return [f"const {name} := {{", *lines, "}"] if lines else [f"const {name} := {{}}"]
    rows_ = [
        "\t" + json.dumps({"id": cid, "model": e["title"], "part": e["part"], "author": e["author"], "licence": e["licence"],
                           "url": e["url"]}, ensure_ascii=False) + ","
        for cid, entries in credits.items() for e in entries
    ]
    return "\n".join([
        "extends RefCounted", "", "## Written by tools/build_tables.py from the per-weapon files. Never edit it.", "",
        *table("WEAPONS", "weapons", weapons), "", *table("ATTACHMENTS", "attachments", attachments), "",
        *(["const CREDITS := [", *rows_, "]"] if rows_ else ["const CREDITS := []"]), "",
    ])


def provides(weapons):
    entries = []
    for wid, row in weapons.items():
        tags = sorted({row["category"], "ww2", *row.get("tags", [])})
        entries.append({"kind": "weapon", "id": wid, "name": row["name"], "slot": CATEGORIES.index(row["category"]) + 1,
                        "category": row["category"], "tags": tags, "script": f"{ADDON}/spawn_provider.gd", "meta": {"asset_root": "."}})
    return {"schema": 1, "title": TITLE, "kinds": ["weapon"], "games": "*", "categories": [{"id": c, "name": CATEGORY_NAMES.get(c, c.capitalize())} for c in CATEGORIES], "entries": entries}


def groups(weapons, attachments):
    def files(i):
        return [f"{ADDON}/assets/models/{i}.*", f"{ADDON}/assets/models/{i}_*", f"_imported/{i}.*", f"_imported/{i}_*"]
    out = {f"weapon-{i}": [*files(i), f"{ADDON}/assets/sounds/{i}/*"] for i in weapons}
    out.update({f"attachment-{i}": files(i) for i in attachments})
    return out


def licence_prefixes(cid, part):
    """The site matches plain path prefixes (longest wins), not globs."""
    if part != "sound":
        # tiers/low holds the Low copies and originals/ (outside the addon) the High ones, the fc-weapon-textures-high pack.
        folders = [f"{ADDON}/{d}/models" for d in ("assets", "tiers/low")] + ["_imported"]
        return [f"{folder}/{cid}{end}" for folder in folders for end in (".", "_")]
    folder = f"{ADDON}/assets/sounds/{cid}"
    # An imported sound loses its folder: only the hash of its source path says whose it is.
    imported = [f"_imported/{f.name}-{hashlib.md5(f'res://{folder}/{f.name}'.encode()).hexdigest()}."
                for f in sorted((ROOT / folder).glob("*")) if f.suffix in (".ogg", ".wav", ".mp3")]
    return [f"{folder}/", *imported]


def licences(credits):
    by_path = {}
    for cid, entries in credits.items():
        for e in entries:
            for path in licence_prefixes(cid, e["part"]):
                if e not in by_path.setdefault(path, []):
                    by_path[path].append(e)
    rows_ = {}
    for path, entries in by_path.items():
        # A file has one entry, so it names every author; the attribution licence leads.
        entries = sorted(entries, key=lambda e: not e["licence"].startswith("CC-BY"))
        join = lambda key: "; ".join(dict.fromkeys(e[key] for e in entries))
        key = (entries[0]["licence"], join("author"), entries[0]["url"], join("title"))
        rows_.setdefault(key, []).append(path)
    out = [{"paths": [""], "licence": "MIT", "author": "gamemann", "url": "https://github.com/zees-games/fc-weapons-ww2",
            "title": "Everything not listed below"}]
    out += [{"paths": paths, "licence": k[0], "author": k[1], "url": k[2], "title": k[3]} for k, paths in rows_.items()]
    return out


def credits_md(credits, names):
    lines = ["Written by `tools/build_tables.py` from `addons/fc_weapons_ww2/credits/`. Code and anything not listed: MIT.", "",
             "| For | Part | Work | Author | Licence | Changes |", "| --- | --- | --- | --- | --- | --- |"]
    for cid, entries in credits.items():
        for e in entries:
            cells = [names[cid], e["part"], f"[{e['title']}]({e['url']})", e["author"],
                     f"[{e['licence']}]({LICENCES[e['licence']]})", e.get("changes", "")]
            lines.append("| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |")
    return "\n".join(lines) + "\n"


CLIP_TITLES = (("draw", "Draw"), ("fire", "Fire"), ("aim", "Aim"), ("reload", "Reload"), ("inspect", "Inspect"))
FIRE_MODES = {0: "semi-automatic", 1: "automatic", 3: "charged"}


def table(head, pairs):
    return ["| " + " | ".join(head) + " |", "|" + " --- |" * len(head), *("| " + " | ".join(p) + " |" for p in pairs)]


def spec_rows(row, spec):
    """(label, value) pairs from docs/specs.json, the pack's definitions as the game builds them."""
    tune, kind = spec["tuning"], row["category"]
    rate = spec["authored_tick_rate"]
    secs = lambda ticks: f"{ticks / rate:.2f} s"
    num = lambda v: f"{v:.4g}"
    out = [("Damage per hit", num(tune["damage"]))]
    if kind == "melee":
        out += [("Reach", num(tune["max_range"])), ("Time between swings", secs(spec["use_interval_ticks"]))]
    elif kind == "thrown":
        out += [("Carried", str(spec["magazine"] + spec["reserve"])), ("Blast damage", num(tune["splash_damage"])),
                ("Blast radius", num(tune["splash_radius"])), ("Time between throws", secs(spec["use_interval_ticks"]))]
        if spec["params"].get("fuse_ticks"):
            out.append(("Fuse", secs(spec["params"]["fuse_ticks"])))
        if spec["params"].get("effect_radius"):
            out.append(("Fire radius", num(spec["params"]["effect_radius"])))
    else:
        out += [("Fire mode", FIRE_MODES[spec["fire_mode"]]), ("Rounds per minute", str(round(60 * rate / spec["use_interval_ticks"]))),
                ("Magazine", str(spec["magazine"])), ("Reserve", str(spec["reserve"])), ("Reload", secs(spec["reload_ticks"])),
                ("Maximum range", num(tune["max_range"])),
                ("Spread (standing / moving / crouched / airborne)",
                 " / ".join(num(tune[k]) for k in ("spread", "spread_moving", "spread_crouched", "spread_airborne"))),
                ("Bloom per shot / maximum", f"{num(tune['bloom'])} / {num(tune['bloom_max'])}"),
                ("Recoil (pitch / yaw)", f"{num(tune['recoil_pitch'])} / {num(tune['recoil_yaw'])}")]
        if tune["splash_damage"]:
            out += [("Blast damage", num(tune["splash_damage"])), ("Blast radius", num(tune["splash_radius"]))]
    return out + [("Draw time", secs(spec["deploy_ticks"])), ("Weight", f"{row['kg']} kg")]


def description(wid):
    lines = (PACK / "weapons" / f"{wid}.gd").read_text().splitlines()
    text = " ".join(t for t in (l[2:].strip() for l in lines if l.startswith("##")) if t)
    # Sentences comparing against an internal weapon id are notes for developers.
    return re.sub(r"\s*Against [a-z]+_[a-z_]+:[^.]*\.", "", text)


def weapon_md(wid, row, spec, attachments, credits):
    name, kind = row["name"], row["category"]
    media = ROOT / "docs" / "media" / wid
    out = ['<p align="right"><a href="../../README.md">← Back to README</a></p>', "", f"## {name}", "",
           f'<img src="../shots/{wid}.jpg" width="480" alt="{name}, side view">', "",
           f"Category `{kind}`, id `{wid}`, built on `{row['base']}`.", "", description(wid), "", "### Specifications", "",
           "Values as the game builds them from the pack; distances, spread and recoil are in the game's own units.", "",
           *table(("Stat", "Value"), spec_rows(row, spec)), "", "### In action", ""]
    shown, missing = [], []
    for clip, title in CLIP_TITLES:
        if clip in ("aim", "reload") and kind in ("melee", "thrown"):
            continue
        if clip == "fire":
            title = {"melee": "Attack", "thrown": "Throw"}.get(kind, title)
        if (media / f"{clip}.gif").is_file():
            shown.append((title, f'<img src="../media/{wid}/{clip}.gif" width="360" alt="{name}: {title.lower()}">'))
        else:
            missing.append((title, skipped(wid, clip) or "not filmed yet"))
    if shown:
        out += ["Filmed in first person in Fatal Contact.", "", *table(("Clip", ""), shown), ""]
    if len({r for _, r in missing}) == 1 and not shown:
        out += [f"No first-person clips or screenshots: {missing[0][1]}.", ""]
    else:
        out += [f"No {title.lower()} clip: {reason}." for title, reason in missing]
        out += [""] if missing else []
    stills = [f'<img src="../media/{wid}/{s}.webp" width="420" alt="{name} {s}">' for s in ("ready", "turned")
              if (media / f"{s}.webp").is_file()]
    if stills:
        out += ["### Screenshots", "", " ".join(stills), ""]
    fitted = sorted((a["name"], a.get("mount", "-"), a.get("description", "-"), aid)
                    for aid, a in attachments.items() if wid in a.get("weapons", []))
    if fitted:
        rows_ = [(f'<img src="../shots/{aid}.jpg" width="200" alt="{n}">' if (ROOT / "docs/shots" / f"{aid}.jpg").is_file()
                  else "removes a part", n, mount, text) for n, mount, text, aid in fitted]
        out += ["### Attachments", "", *table(("", "Attachment", "Mount", "What it does"), rows_), ""]
    models = [f"[{e['title']}]({e['url']}) by {e['author']} ({e['licence']})" for e in credits.get(wid, []) if e["part"] == "model"]
    if models:
        out += ["### Model", "", f"{'; '.join(models)}. Every part's credit is in [CREDITS.md](../../CREDITS.md).", ""]
    return "\n".join(out).rstrip() + "\n"


def readme_md(text, weapons, attachments, credits):
    """README.md with the weapon list between its markers rewritten from the rows."""
    lines = ["| | Weapon | Kind | Rounds | Attachments | Model by |", "| --- | --- | --- | --- | --- | --- |"]
    for wid, row in sorted(weapons.items(), key=lambda w: (CATEGORIES.index(w[1]["category"]), w[1]["name"])):
        fitted = ", ".join(sorted(a["name"] for a in attachments.values() if wid in a.get("weapons", [])))
        by = ", ".join(f"[{e['author']}]({e['url']}) ({e['licence']})" for e in credits.get(wid, []) if e["part"] == "model")
        rounds = str(row.get("magazine") or "-") if row["category"] not in ("melee", "thrown") else "-"
        shot = f'<img src="docs/shots/{wid}.jpg" width="240" alt="{row["name"]}">'
        cells = [shot, f"[{row['name']}](docs/weapons/{wid}.md)", row["category"], rounds, fitted or "-", by or "-"]
        lines.append("| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |")
    lines += ["", "### Attachments", "", "| | Attachment | Mount | Fits | Model by |", "| --- | --- | --- | --- | --- |"]
    for aid, row in sorted(attachments.items(), key=lambda a: a[1]["name"]):
        fits = ", ".join(weapons[w]["name"] for w in row.get("weapons", []) if w in weapons)
        by = ", ".join(f"[{e['author']}]({e['url']}) ({e['licence']})" for e in credits.get(aid, []) if e["part"] == "model")
        # A part that only removes something from the gun has no picture of its own.
        image = ROOT / "docs" / "shots" / f"{aid}.jpg"
        shot = f'<img src="docs/shots/{aid}.jpg" width="240" alt="{row["name"]}">' if image.exists() else "removes a part"
        cells = [shot, row["name"], row.get("mount", "-"), fits or "-", by or "-"]
        lines.append("| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |")
    start, end = "<!-- weapons -->", "<!-- /weapons -->"
    if start not in text or end not in text:
        raise Problem(f"README.md: needs the {start} and {end} markers")
    head, rest = text.split(start, 1)
    body = [f"{len(weapons)} weapons, {len(attachments)} attachments.", "", *lines]
    return head + start + "\n" + "\n".join(body) + "\n" + end + rest.split(end, 1)[1]


def main():
    weapons, attachments = rows("weapons"), rows("attachments")
    ids = [*weapons, *attachments]
    credits = read_credits(ids)
    problems = [*check_weapons(weapons), *check_attachments(attachments, weapons), *check_credits(credits, ids)]
    if problems:
        raise Problem("\n".join(problems))
    dump = lambda d: json.dumps(d, indent="\t", ensure_ascii=False) + "\n"
    names = {i: r["name"] for i, r in (weapons | attachments).items()}
    files = {
        PACK / "ww2_index.gd": index_gd(weapons, attachments, credits),
        ROOT / "provides.json": dump(provides(weapons)),
        ROOT / "groups.json": dump(groups(weapons, attachments)),
        ROOT / "licence.json": dump(licences(credits)),
        ROOT / "CREDITS.md": '<p align="right"><a href="README.md">← Back to README</a></p>\n\n' + credits_md(credits, names),
        ROOT / "README.md": readme_md((ROOT / "README.md").read_text(), weapons, attachments, credits),
    }
    specs = json.loads((ROOT / "docs" / "specs.json").read_text())
    if set(specs) != set(weapons):
        raise Problem("docs/specs.json: not the same weapons as the pack, run tools/gen_media.py")
    for wid, row in weapons.items():
        files[ROOT / "docs" / "weapons" / f"{wid}.md"] = weapon_md(wid, row, specs[wid], attachments, credits)
    stale = [p for p, text in files.items() if not p.is_file() or p.read_text() != text]
    if "--check" in sys.argv:
        if stale:
            raise Problem("stale, run tools/build_tables.py: " + ", ".join(str(p.relative_to(ROOT)) for p in stale))
    else:
        (ROOT / "docs" / "weapons").mkdir(exist_ok=True)
        for p in stale:
            p.write_text(files[p])
    share_alike = [i for i, es in credits.items() if any("-SA-" in e["licence"] for e in es)]
    if share_alike:
        print("share-alike, flag in your report:", ", ".join(share_alike))
    print(f"{len(weapons)} weapons, {len(attachments)} attachments, {0 if '--check' in sys.argv else len(stale)} files written")


if __name__ == "__main__":
    try:
        main()
    except Problem as problem:
        sys.exit(f"build_tables: {problem}")
