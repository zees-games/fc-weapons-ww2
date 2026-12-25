extends RefCounted

## The pack's attachments, from attachments/<id>.gd: real accessories only, each naming the guns it was made for.

const _Index := preload("res://addons/fc_weapons_ww2/ww2_index.gd")
const _Art := preload("res://addons/fc_weapons/art/aw_attachment_art.gd")

const SOURCE := &"fc_weapons_ww2"
const MODELS := "res://addons/fc_weapons_ww2/assets/models/"
const ITEM_PREFIX := "att_"


static func ids() -> Array[StringName]:
	var out: Array[StringName] = []
	out.assign(_Index.ATTACHMENTS.keys())
	return out


static func row(id: StringName) -> Dictionary:
	var script: Script = _Index.ATTACHMENTS.get(id)
	return {} if script == null else script.get_script_constant_map().get("ROW", {})


static func model_path(id: StringName) -> String:
	return str(row(id).get("model", MODELS + String(id) + ".glb"))


static func all() -> Array[GSWeaponAttachment]:
	var out: Array[GSWeaponAttachment] = []
	for id in ids():
		out.append(build(id, row(id)))
	return out


static func build(id: StringName, from: Dictionary) -> GSWeaponAttachment:
	var a := GSWeaponAttachment.new()
	a.id = id
	a.display_name = str(from["name"])
	a.description = str(from.get("description", ""))
	a.mount = StringName(from["mount"])
	a.item_id = StringName(ITEM_PREFIX + String(id))
	a.model = model_path(id)
	a.fits_weapons.assign(from["weapons"])
	a.blocks.assign(from.get("blocks", []))
	a.tags_added.assign(from.get("tags_added", []))
	a.scale = (from.get("scale", {}) as Dictionary).duplicate()
	a.add = (from.get("add", {}) as Dictionary).duplicate()
	a.params_set = (from.get("params", {}) as Dictionary).duplicate(true)
	if from.has("zoom"):
		a.params_set[GSWeaponAttachment.PARAM_ZOOM] = float(from["zoom"])
	return a


## What the rig draws for [param id] (`{path, hides, aim, zoom, suppressed}`); empty for an id that is not this pack's.
static func art_of(id: StringName) -> Dictionary:
	var from := row(id)
	if from.is_empty():
		return {}
	return {"path": model_path(id), "hides": from.get("hides", []), "aim": StringName(from.get("aim", &"")), "zoom": float(from.get("zoom", 0.0)),
		"suppressed": bool((from.get("params", {}) as Dictionary).get("suppressed", false))}


## Lets fc-weapons' rigs draw these parts; idempotent.
static func register_art() -> void:
	_Art.add_source(SOURCE, Callable(load("res://addons/fc_weapons_ww2/ww2_attachments.gd"), &"art_of"))
