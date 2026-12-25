extends RefCounted

## What a game reads by path from an addon that brings weapons (see fc-weapons' AwPackSource). Static, plain data; nothing is
## placed in the world here.

const _Pack := preload("res://addons/fc_weapons_ww2/ww2_pack.gd")
const _Art := preload("res://addons/fc_weapons_ww2/ww2_art.gd")
const _Attachments := preload("res://addons/fc_weapons_ww2/ww2_attachments.gd")
const _Sounds := preload("res://addons/fc_weapons_ww2/ww2_sounds.gd")
const _Index := preload("res://addons/fc_weapons_ww2/ww2_index.gd")

const CATEGORY := "WW2 weapons"


static func weapon_defs(types: Dictionary = {}) -> Array[GSWeaponDef]:
	return _Pack.weapons(types)


## Weapon id -> row for the host's rig.
static func art_rows() -> Dictionary:
	return _Art.rows()


## Weapon id -> sound class; also registers the recordings the pack ships.
static func sound_classes() -> Dictionary:
	_Sounds.register()
	return _Sounds.classes()


## The attachments of this pack, each fitted only to the guns it names; also registers their art.
static func attachment_defs() -> Array[GSWeaponAttachment]:
	_Attachments.register_art()
	return _Attachments.all()


static func attachments() -> GSWeaponAttachments:
	var out := GSWeaponAttachments.new()
	for a in attachment_defs():
		out.add(a)
	return out


static func spawn_entries() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for id in _Pack.ids():
		out.append({
			"category": CATEGORY, "id": id, "name": str(_Pack.row(id)["name"]), "icon": "", "kind": "weapon",
			"spawn": {"weapon": id}, "cfg_hint": "cfg/addons/fc_weapons_ww2/weapon/%s.yml" % id,
		})
	return out


## Who made each model and sound, as rows {id, model, author, licence, url}.
static func credits() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	out.assign(_Index.CREDITS)
	return out
