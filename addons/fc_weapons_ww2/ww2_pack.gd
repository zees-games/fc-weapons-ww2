extends RefCounted

## Builds the pack's weapon definitions from the per-weapon rows (weapons/<id>.gd). A row names the fc-weapons gun it is
## balanced from (`base`) and only what differs; see docs/adding-a-weapon.md for every key.

const _Index := preload("ww2_index.gd")
const _Base := preload("res://addons/fc_weapons/aw_weapon_pack.gd")

const ADDON := "fc_weapons_ww2"
## What a row's own file starts with; [method own_path] makes it a full path.
const OWN := "assets/"

## Carried by every gun of the pack: fc-weapons' generic attachments skip it, only parts that name the gun fit.
const TAG_OWN_PARTS := &"own_parts"
const TAG_PACK := &"ww2"

## Category -> slot, as fc-weapons numbers them.
const SLOTS := {
	&"melee": _Base.SLOT_MELEE, &"sidearm": _Base.SLOT_SIDEARM, &"primary": _Base.SLOT_PRIMARY,
	&"heavy": _Base.SLOT_HEAVY, &"thrown": _Base.SLOT_THROWN,
}
const FIRE := {&"semi": GSWeaponDef.Fire.SEMI, &"auto": GSWeaponDef.Fire.AUTO, &"burst": GSWeaponDef.Fire.BURST, &"charge": GSWeaponDef.Fire.CHARGE}

## How far a gun is pushed back by a wall, by category (fc-weapons' own numbers).
const WALL := {
	&"primary": {"wall_max": 0.7, "wall_push": 1.2}, &"heavy": {"wall_max": 0.8, "wall_push": 1.3}, &"melee": {"wall_reach": 0.6},
}

## Row key -> def property, for seconds turned into ticks.
const SECONDS := {"reload": &"reload_ticks", "reload_start": &"reload_start_ticks", "deploy": &"deploy_ticks", "holster": &"holster_ticks"}
const PLAIN := {"ammo": &"ammo_type", "magazine": &"magazine", "per_round": &"reload_per_round", "kg": &"weight"}

## The host's game id for the game tier of the profiles (`cfg/game/<game>/weapon`); empty skips it.
static var game: String = ""
## A mounted pack's `cfg` root, the weakest root.
static var pack_cfg_root: String = ""
## Profiles that failed to load in the last [method weapons].
static var errors: PackedStringArray = PackedStringArray()


## The folder this pack runs from: `res://addons/fc_weapons_ww2` when linked, the pack's own prefix when mounted from the
## Workshop. Nothing here may name the folder outright, because publishing does not rewrite paths inside scripts.
static func home() -> String:
	return (_Index as Script).resource_path.get_base_dir()


static func own_path(path: String) -> String:
	return home().path_join(path) if path.begins_with(OWN) else path


static func ids() -> Array[StringName]:
	var out: Array[StringName] = []
	out.assign(_Index.WEAPONS.keys())
	return out


static func row(id: StringName) -> Dictionary:
	var script: Script = _Index.WEAPONS.get(id)
	return {} if script == null else script.get_script_constant_map().get("ROW", {})


## Every weapon, freshly built (a rig may keep and change its own), tuned by cfg/addons/fc_weapons_ww2/weapon/<id>.yml.
static func weapons(types: Dictionary = {}, profiled: bool = true) -> Array[GSWeaponDef]:
	var out: Array[GSWeaponDef] = []
	for id in ids():
		out.append(build(id, row(id), types))
	if profiled:
		errors = GSWeaponProfiles.tune(out, GSWeaponProfiles.overlay_set(ADDON, game, pack_cfg_root))
	return out


static func build(id: StringName, from: Dictionary, types: Dictionary = {}) -> GSWeaponDef:
	var def: GSWeaponDef = Callable(_Base, StringName(from["base"])).call(types)
	var category := StringName(from["category"])
	def.id = id
	def.display_name = str(from["name"])
	def.slot = int(SLOTS[category])
	def.weight = float(_Base.WEIGHTS.get(StringName(from["base"]), def.weight))
	var explosive := def.tags.has(&"explosive")
	_tags(def, category, from)
	_numbers(def, from)
	if explosive and not def.tags.has(&"explosive"):
		def.tags.append(&"explosive")
	if def.fire_mode == GSWeaponDef.Fire.AUTO and not def.tags.has(&"automatic"):
		def.tags.append(&"automatic")
	_ballistics(def.tuning as GSWeaponBallistics, from)
	def.params = def.params.duplicate(true)
	# The game's own launcher rules (`sv_rocket_*`) rewrite every tube that carries this; these keep their rows' numbers.
	def.params.erase(&"rocket_tube")
	var ads: Dictionary = (WALL.get(category, {}) as Dictionary).duplicate()
	ads.merge((from.get("art", {}) as Dictionary).get("ads", {}) as Dictionary, true)
	if not ads.is_empty():
		def.params[&"ads"] = ads
	def.params.merge((from.get("params", {}) as Dictionary).duplicate(true), true)
	def.mounts.assign(from.get("mounts", []))
	return def


static func _tags(def: GSWeaponDef, category: StringName, from: Dictionary) -> void:
	var tags: Array[StringName] = [category, TAG_PACK, TAG_OWN_PARTS]
	for tag in from.get("tags", []):
		if not tags.has(StringName(tag)):
			tags.append(StringName(tag))
	def.tags.assign(tags)


static func _numbers(def: GSWeaponDef, from: Dictionary) -> void:
	if from.has("fire"):
		def.fire_mode = FIRE[StringName(from["fire"])]
		def.fire_modes = GSWeaponDef.selector_modes(def.fire_mode, false)
	if from.has("modes"):
		def.fire_modes = PackedStringArray(from["modes"])
	if from.has("rpm"):
		def.use_interval_ticks = _Base.rpm_ticks(float(from["rpm"]))
	if from.has("reserve"):
		def.reserve = int(from["reserve"])
		def.reserve_max = int(from.get("reserve_max", def.reserve * 2))
	for key: String in SECONDS:
		if from.has(key):
			def.set(SECONDS[key], _Base.sec_ticks(float(from[key])))
	for key: String in PLAIN:
		if from.has(key):
			def.set(PLAIN[key], from[key])
	var extra: Dictionary = from.get("def", {})
	for key: Variant in extra:
		def.set(StringName(key), extra[key])


static func _ballistics(b: GSWeaponBallistics, from: Dictionary) -> void:
	if from.has("damage"):
		b.damage = float(from["damage"])
	if from.has("range"):
		b.max_range = float(from["range"])
	if from.has("spread"):
		var s: Array = from["spread"]
		_Base._spread(b, s[0], s[1], s[2], s[3])
	if from.has("bloom"):
		var g: Array = from["bloom"]
		_Base._bloom(b, g[0], g[1], g[2] if g.size() > 2 else -1.0)
	if from.has("recoil"):
		_Base._recoil(b, from["recoil"][0], from["recoil"][1])
	var extra: Dictionary = from.get("tuning", {})
	for key: Variant in extra:
		b.set(StringName(key), extra[key])
