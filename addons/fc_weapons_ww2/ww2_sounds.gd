extends RefCounted

## Each weapon's sounds, found by file name under assets/sounds/<id>/: the layered shot (attack_N, body_N, tail_outdoor_N,
## far_N), the handling stages below, a melee swing or a thrown weapon's throw, a blade's hit, a suppressed shot, and a
## grenade's or rocket's detonation (blast_N) and burning loop (fire). A missing file falls back to the row's sound class.

const _Pack := preload("ww2_pack.gd")
const _Sound := preload("res://addons/fc_weapons/view/aw_weapon_sound.gd")

const GRENADE := "res://addons/fc_weapons/view/aw_grenade_sound.gd"
## Stages only an fc-weapons with per-weapon overrides (level 96) reads; an older one never asks for them.
const OVERRIDE_STAGES: Array[StringName] = [&"pin_pull", &"hit", &"suppressed"]
## fc-weapons' register of other packs' guns; an older fc-weapons has none and plays the shot's attack alone.
const GUNS := "res://addons/fc_weapons/content/aw_pack_guns.gd"
const SOUNDS := "assets/sounds/"
## One-shot stages a gun may ship as <stage>.ogg.
const STAGES: Array[StringName] = [&"reload_out", &"reload_in", &"dry", &"equip", &"last_shot"]
## The one sound of a weapon with no shot, <use>.ogg.
const USES: Array[StringName] = [&"swing", &"throw"]


## Where [param id]'s recordings are, ending in a slash.
static func dir_of(id: StringName) -> String:
	return _Pack.own_path(SOUNDS + String(id) + "/")


static func classes() -> Dictionary:
	var out := {}
	for id in _Pack.ids():
		out[id] = StringName(_Pack.row(id).get("sound", &"rifle"))
	return out


## Hands the shipped recordings to fc-weapons; idempotent.
static func register() -> void:
	var by_id := classes()
	var guns: Script = load(GUNS) if ResourceLoader.exists(GUNS) else null
	for id: StringName in by_id:
		var dir := dir_of(id)
		for stage in STAGES + OVERRIDE_STAGES:
			var path := dir + String(stage) + ".ogg"
			if ResourceLoader.exists(path):
				_Sound.set_stage_stream(id, stage, load(path))
		for use in USES:
			var path := dir + String(use) + ".ogg"
			if ResourceLoader.exists(path):
				_Sound.set_stream(id, load(path))
		_detonation(id, dir)
		if guns != null and ResourceLoader.exists(dir + "attack_0.ogg"):
			guns.call(&"add", id, dir, by_id[id])


## A pack grenade's or rocket's own detonation takes and fire, where fc-weapons can take them.
static func _detonation(id: StringName, dir: String) -> void:
	var grenade: Script = load(GRENADE)
	if not grenade.get_script_method_list().any(func(m: Dictionary) -> bool: return m["name"] == "set_takes"):
		return
	var takes: Array = []
	while ResourceLoader.exists("%sblast_%d.ogg" % [dir, takes.size()]):
		takes.append(load("%sblast_%d.ogg" % [dir, takes.size()]))
	if not takes.is_empty():
		grenade.call(&"set_takes", id, takes)
	if ResourceLoader.exists(dir + "fire.ogg"):
		var loop: AudioStreamOggVorbis = load(dir + "fire.ogg")
		loop.loop = true
		grenade.call(&"set_fire_loop", id, loop)
