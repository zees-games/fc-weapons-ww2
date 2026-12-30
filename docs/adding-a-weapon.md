<p align="right"><a href="../README.md">← Back to README</a></p>

A weapon is a handful of files named after its id. Nobody edits a shared table: `tools/build_tables.py` writes them all.

## Files

| File (under `addons/fc_weapons_ww2/`) | Needed | What |
| --- | --- | --- |
| `weapons/<id>.gd` | yes | `const ROW := {...}`: numbers, tags, mounts, sound class, art row |
| `assets/models/<id>.glb` | yes | the model (or name another in `art.model`) |
| `credits/<id>.json` | yes | who made the model and the sounds, and the licence |
| `assets/sounds/<id>/*.ogg` | no | the gun's own recordings; without them it uses its sound class |
| `attachments/<id>_<part>.gd` | no | one accessory, with its own model and credits file |
| `cfg/addons/fc_weapons_ww2/weapon/<id>.yml` | no | tuning a server owner may override |

Ids start with `ww2_`. An attachment's id is the gun's id plus the part: `ww2_m1_garand_m84`.

## Steps

```sh
tools/link_addons.sh              # once per worktree: links fc_weapons and the gs-* addons
# add the files above
python3 tools/build_tables.py     # writes ww2_index.gd, provides.json, groups.json, licence.json, CREDITS.md
```

Run the suite `examples/ww2_selftest.tscn` headless; it checks every weapon it finds, so it needs no edit. Commit your files with the
generated ones. **On a rebase conflict in a generated file, take either side and run `build_tables.py` again.** CI refuses stale
tables (`--check`), and so does the push gate where it is installed (README).

## weapons/&lt;id&gt;.gd

```gdscript
extends RefCounted

const ROW := {
	"id": &"ww2_example", "name": "Example rifle", "category": "primary", "base": "marksman",
	"fire": "semi", "rpm": 60, "damage": 70, "magazine": 5, "reserve": 40, "reload": 2.6, "kg": 3.9,
	"spread": [0.2, 3.0, 6.0, 0.3], "recoil": [2.0, 0.3], "range": 250,
	"tags": ["bolt"], "mounts": ["optic", "bayonet"], "sound": "marksman",
	"art": {"muzzle": 0.8, "bolt_node": "bolt", "reload": {"style": "bolt", "clip": 5}, "view": {"aim": Vector3(0.0, -0.05, -0.4)}},
}
```

ROW holds literals only (no constants, no calls but `Vector2/3/4` and `Color`), and closes with `}` at the start of a line.

| Key | Meaning |
| --- | --- |
| `category` | `melee`, `sidearm`, `primary`, `heavy` or `thrown`; decides the slot. Machine guns are `primary`, launchers `heavy` |
| `base` | the fc-weapons builder it is balanced from, by function name in `aw_weapon_pack.gd`: `pistol`, `revolver`, `smg`, `carbine`, `rifle`, `battle_rifle`, `marksman` (bolt action), `lmg`, `shotgun`, `launcher`, `frag`, `incendiary`, `knife`... Everything not named in the row comes from it |
| `fire`, `modes` | `semi`, `auto`, `burst` or `charge`; `modes` is the selector, such as `["auto", "semi"]` |
| `rpm`, `damage`, `range` | rounds a minute, damage a hit (a pellet, for a shotgun), metres |
| `magazine`, `reserve`, `reserve_max`, `per_round` | rounds; `per_round` loads one at a time |
| `reload`, `reload_start`, `deploy`, `holster` | seconds |
| `kg` | real weight, empty |
| `spread` | degrees: still, moving, airborne, crouched |
| `bloom` | degrees: added a shot, most, recovered a second (optional) |
| `recoil` | degrees a shot: pitch, yaw |
| `tags` | `scoped` for a gun that always has a scope; `ww2` and `own_parts` are added for you |
| `mounts` | `optic`, `muzzle`, `magazine`, `bayonet`, `bipod`: only those an accessory in the pack uses |
| `sound` | fc-weapons sound class for whatever you do not record (`rifle`, `pistol`, `smg`, `shotgun`, `marksman`...) |
| `tuning`, `def`, `params` | any other property of `GSWeaponBallistics`, `GSWeaponDef` or its `params` |
| `art` | the row `AwArtDress` reads; `view` is merged over the category's defaults; `ads` holds aiming values (`AwAdsRules.SPECS`): `"iron_cut": 0.0` keeps an aperture sight whole, where the default clears 2 degrees round the aim line |
| `art.last_shot` | what the shot that empties the gun does, all optional: `eject` throws the `mag_node` clear (`velocity` right, up, back in metres a second; `spin` in radians a second) without its child node `rounds`, `hold_open` keeps the `bolt_node` back until a reload has seated, `cue` plays a sound the gun ships |

Research the real figures first, then balance against the `base` gun: a weapon should be a choice, not an upgrade.

## Model

Binary glTF, metres, `-Z` to the muzzle, `+Y` up, **origin where the firing hand's palm holds the grip**, textures embedded, 60 000
triangles at most (aim for 25 000 and 2K textures). Apply every transform. No insignia of the Nazi state, on the model or in a texture.

| Node | Needed | Where |
| --- | --- | --- |
| `sight_rear`, `sight_front` | every gun | empties on the line of the iron sights: in the rear notch or aperture, at the front post's tip |
| `socket_<mount>` | one per mount | empty where the accessory's origin goes, unrotated |
| `magazine` | if it comes off | its own mesh, named in `art.mag_node` |
| `bolt` or `slide` | if it moves | its own mesh, named in `art.bolt_node`; `bolt_travel` metres back, `bolt_lift` degrees |
| `grip` | no | never a separate node: the origin is the grip |

`art.muzzle` is the metres from the origin to the muzzle, `muzzle_offset` its height. `view.aim` puts the eye behind the iron sights:
`Vector3(0, -(sight height), z)`, in model metres; the rig applies `view.scale`.

## attachments/&lt;id&gt;.gd

```gdscript
extends RefCounted

const ROW := {
	"id": &"ww2_example_scope", "name": "Example 4x", "description": "...", "mount": "optic", "weapons": ["ww2_example"],
	"aim": "scoped", "zoom": 0.25, "hides": [], "scale": {"deploy_ticks": 1.1},
}
```

| Key | Meaning |
| --- | --- |
| `mount` | the socket it goes on; the gun must list it in `mounts` |
| `weapons` | the guns it was really issued for; nothing else can take it |
| `aim` | `glass` (look through its `*_glass` mesh) or `scoped` (full scope view); leave out for a part you do not aim with |
| `zoom` | field-of-view factor when aimed |
| `scale`, `add`, `params`, `tags_added` | what it changes: factors, additions, `params` values, extra tags |
| `hides` | nodes of the gun it replaces, such as `magazine` |

A bayonet is mount `bayonet`, a bipod mount `bipod`, never `underbarrel`: that mount moves the supporting hand onto the part.
fc-weapons' modern optics and suppressors do not fit this pack's guns, because each carries the tag `own_parts`.

## credits/&lt;id&gt;.json

```json
[
	{"part": "model", "title": "Work's title", "author": "Name", "licence": "CC-BY-4.0", "url": "https://...", "changes": "split the bolt, new origin"},
	{"part": "sound", "title": "...", "author": "...", "licence": "CC0-1.0", "url": "https://..."}
]
```

Allowed: `CC0-1.0`, `CC-BY-3.0`, `CC-BY-4.0`, `CC-BY-SA-3.0`, `CC-BY-SA-4.0` (say so in your report), `MIT`, `public-domain`. Your own
model: author `gamemann`, licence `MIT`, url of this repository.

## Sounds

OGG Vorbis, mono, 44.1 kHz, in `assets/sounds/<id>/`:

| File | What |
| --- | --- |
| `attack_0.ogg`, `attack_1.ogg`... | the crack; with `body_N`, `tail_outdoor_N` and `far_N` it makes the layered shot |
| `reload_out.ogg`, `reload_in.ogg`, `dry.ogg`, `equip.ogg` | handling, one each |
| `last_shot.ogg` | played with the shot that empties the gun, when the row's `last_shot` has `"cue": "last_shot"` |

`tools/make_sounds.py` cuts them from the source recordings by the recipe in `tools/sounds/<id>.json`; copy the Garand's. The layered
shot needs an fc-weapons that has `content/aw_pack_guns.gd`; an older one plays `attack_N` alone.

## Before you call it done

| Check | How |
| --- | --- |
| The tables are fresh | `python3 tools/build_tables.py --check` |
| The suite passes | `examples/ww2_selftest.tscn`, with no `Parse Error` in the log |
| It looks right | `bash tools/render_weapon.sh screenshots/<id> <id>` on a machine with a GPU, then look at both sheets: hip, irons, each accessory, reload, held |
| The licence is real | the uploader made it, the licence allows it, and it is in the credits file |
