extends RefCounted

## Each weapon's sounds, found by file name under assets/sounds/<id>/: the layered shot (attack_N, body_N, tail_outdoor_N,
## far_N) and the handling stages below. A missing file falls back to the row's sound class.

const _Pack := preload("res://addons/fc_weapons_ww2/ww2_pack.gd")
const _Sound := preload("res://addons/fc_weapons/view/aw_weapon_sound.gd")

## fc-weapons' register of other packs' guns; an older fc-weapons has none and plays the shot's attack alone.
const GUNS := "res://addons/fc_weapons/content/aw_pack_guns.gd"
const SOUNDS := "res://addons/fc_weapons_ww2/assets/sounds/"
## One-shot stages a gun may ship as <stage>.ogg.
const STAGES: Array[StringName] = [&"reload_out", &"reload_in", &"dry", &"equip"]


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
		var dir := SOUNDS + String(id) + "/"
		for stage in STAGES:
			var path := dir + String(stage) + ".ogg"
			if ResourceLoader.exists(path):
				_Sound.set_stage_stream(id, stage, load(path))
		if guns != null and ResourceLoader.exists(dir + "attack_0.ogg"):
			guns.call(&"add", id, dir, by_id[id])
