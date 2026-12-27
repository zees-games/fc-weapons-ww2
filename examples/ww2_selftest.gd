extends Node

## The headless suite. Every check runs over whatever weapons the pack has, so adding one needs no edit here.

const _Pack := preload("res://addons/fc_weapons_ww2/ww2_pack.gd")
const _Provider := preload("res://addons/fc_weapons_ww2/spawn_provider.gd")
const _Attachments := preload("res://addons/fc_weapons_ww2/ww2_attachments.gd")
const _Art := preload("res://addons/fc_weapons_ww2/ww2_art.gd")
const _Source := preload("res://addons/fc_weapons/content/aw_pack_source.gd")
const _AttachmentArt := preload("res://addons/fc_weapons/art/aw_attachment_art.gd")
const _Sounds := preload("res://addons/fc_weapons_ww2/ww2_sounds.gd")
const _Sound := preload("res://addons/fc_weapons/view/aw_weapon_sound.gd")
const _Tiers := preload("res://addons/fc_weapons/art/aw_texture_tiers.gd")

## Muzzle to butt, metres, of anything a player can carry here.
const LENGTH := Vector2(0.05, 2.0)
const TRIANGLES_MAX := 40000
## The budget of one model file, set from fc-weapons: most of its guns hold under 40 million texels (its LMG is the
## one far over), no side passes 2048, and a projectile seen for a moment gets 1024. See tools/shrink_textures.py.
const TEXELS_MAX := 40_000_000
const SIDE_MAX := 2048
const ROUND_SIDE_MAX := 1024
const MODEL_DIR := "res://addons/fc_weapons_ww2/assets/models"
const EXPLOSIVE_BASES := ["launcher", "frag", "sticky", "flash", "smoke", "incendiary"]
## Guns that were never made with a semi-automatic setting.
const FULL_AUTO_ONLY: Array[StringName] = [&"ww2_mp40", &"ww2_m3_greasegun", &"ww2_bar_m1918a2", &"ww2_dp27", &"ww2_mg42"]

var _checks := 0
var _failures := 0
var _sections := 0


func _ready() -> void:
	print("fc-weapons-ww2 self-test")
	_definitions()
	_provider()
	_models()
	_attachment_fits()
	_attachment_models()
	_registers()
	_sounds()
	_effects()
	_budget()
	_projectiles()
	_overrides()
	_texture_tiers()
	var done := _failures == 0 and _sections == 12
	print("%d checks, %d failed, %d/12 sections" % [_checks, _failures, _sections])
	print("PASS" if done else "FAIL")
	get_tree().quit(0 if done else 1)


func _check(ok: bool, what: String) -> void:
	_checks += 1
	if not ok:
		_failures += 1
		print("  FAIL %s" % what)


## Every texture over 512 or 1024 px has its Low or Medium file, and every model follows the setting.
func _texture_tiers() -> void:
	var root := "res://addons/fc_weapons_ww2"
	var tiers := _Tiers.module()
	for file: String in ResourceLoader.list_directory(MODEL_DIR):
		if file.ends_with(".jpg") or file.ends_with(".png"):
			var texture := load("%s/%s" % [MODEL_DIR, file]) as Texture2D
			if maxi(texture.get_width(), texture.get_height()) > 512:
				_check(ResourceLoader.exists("%s/tiers/low/models/%s" % [root, file]), "%s: has a Low texture (fc-weapons tools/texture_tiers.py)" % file)
			if maxi(texture.get_width(), texture.get_height()) > 1024:
				_check(ResourceLoader.exists("%s/tiers/medium/models/%s" % [root, file]), "%s: has a Medium texture (fc-weapons tools/texture_tiers.py)" % file)
		elif file.ends_with(".glb") and tiers != null:
			var model := (ResourceLoader.load("%s/%s" % [MODEL_DIR, file], "", ResourceLoader.CACHE_MODE_IGNORE_DEEP) as PackedScene).instantiate()
			tiers.call(&"reset")
			_Tiers.follow(model)
			tiers.call(&"set_quality", "low")
			var largest := 0
			for node: Node in model.find_children("*", "MeshInstance3D", true, false):
				var mesh_node := node as MeshInstance3D
				for surface: int in mesh_node.mesh.get_surface_count():
					var material := mesh_node.get_active_material(surface) as BaseMaterial3D
					if material != null and material.albedo_texture != null:
						largest = maxi(largest, material.albedo_texture.get_width())
			_check(largest <= 512, "%s: Low puts it on 512 px or less (%d)" % [file, largest])
			model.free()
	if tiers != null:
		tiers.call(&"reset")
	_sections += 1


func _definitions() -> void:
	for def in _Pack.weapons():
		var id := String(def.id)
		_check(id.begins_with("ww2_"), "%s: id prefix" % id)
		_check(def.display_name != "" and def.weight > 0.0, "%s: name and weight" % id)
		_check(def.tags.has(_Pack.TAG_OWN_PARTS), "%s: carries own_parts" % id)
		_check(def.tuning != null and def.behaviour_path != "", "%s: behaviour and tuning" % id)
		_check(def.use_interval_ticks > 0, "%s: fires at some rate" % id)
		_check(def.tags.has(&"automatic") == (def.fire_mode == GSWeaponDef.Fire.AUTO), "%s: tagged automatic when it is" % id)
		_check(def.tags.has(&"explosive") == bool(_Pack.row(id)["base"] in EXPLOSIVE_BASES), "%s: tagged explosive when it is" % id)
		_check(not (def.id in FULL_AUTO_ONLY) or def.fire_modes == PackedStringArray(["auto"]), "%s: has no semi-automatic setting" % id)
		_rocket_rules(def)
		var ads: Dictionary = (_Pack.row(id).get("art", {}) as Dictionary).get("ads", {})
		var given: Dictionary = def.params.get("ads", {})
		var rules := AwAdsRules.new()
		rules.set_def_row(id, given)
		_check(ads.keys().all(func(key: String) -> bool: return rules.value_for(id, key) == ads[key]), "%s: the row's aiming values reach the rules" % id)
	_check(_Pack.errors.is_empty(), "profiles load: %s" % ", ".join(_Pack.errors))
	_sections += 1


## fc-weapons' `sv_rocket_launcher_*` numbers are for its own launcher: a game puts them on every def it has.
func _rocket_rules(def: GSWeaponDef) -> void:
	var b := def.tuning as GSWeaponBallistics
	var before := [def.magazine, def.reserve, def.reserve_max, b.splash_radius, b.splash_damage] if b != null else []
	AwRocketRules.new().apply(def)
	_check(b == null or before == [def.magazine, def.reserve, def.reserve_max, b.splash_radius, b.splash_damage], "%s: keeps its own tube and blast under the rocket rules" % def.id)


func _provider() -> void:
	var count := _Pack.ids().size()
	_check(_Provider.weapon_defs().size() == count, "a def per weapon")
	_check(_Provider.art_rows().size() == count, "an art row per weapon")
	_check(_Provider.sound_classes().size() == count, "a sound class per weapon")
	_check(_Provider.spawn_entries().size() == count, "a spawn entry per weapon")
	for row in _Provider.credits():
		_check(str(row["author"]) != "" and str(row["url"]) != "", "%s: credited" % row["id"])
	_sections += 1


func _models() -> void:
	for id in _Pack.ids():
		var row := _Art.row(id)
		var scene := load(str(row["model"])) as PackedScene
		_check(scene != null, "%s: model loads" % id)
		if scene == null:
			continue
		var root := scene.instantiate() as Node3D
		add_child(root)
		_model(String(id), row, root)
		for mount in _Pack.row(id).get("mounts", []):
			_check(root.find_child("socket_%s" % mount, true, false) != null, "%s: node socket_%s" % [id, mount])
		root.queue_free()
	_sections += 1


func _model(id: String, row: Dictionary, root: Node3D) -> void:
	var box := _bounds(root)
	_check(box.size.z > LENGTH.x and box.size.z < LENGTH.y, "%s: length %.2f m" % [id, box.size.z])
	_check(box.grow(0.02).has_point(Vector3.ZERO), "%s: origin at the grip, inside %s" % [id, box])
	_check(_triangles(root) <= TRIANGLES_MAX, "%s: %d triangles" % [id, _triangles(root)])
	for key in ["mag_node", "bolt_node"]:
		if row.has(key):
			_check(root.find_child(str(row[key]), true, false) != null, "%s: %s '%s'" % [id, key, row[key]])
	if row["motion"] != "gun":
		return
	var last: Dictionary = row.get("last_shot", {})
	if last.has("cue"):
		_check(ResourceLoader.exists("res://addons/fc_weapons_ww2/assets/sounds/%s/%s.ogg" % [id, last["cue"]]), "%s: the last shot's sound ships" % id)
	if last.get("eject", false):
		_check(row.has("mag_node"), "%s: the last shot has a magazine to throw" % id)
	if last.has("rounds"):
		var mag := root.find_child(str(row.get("mag_node", "")), true, false)
		_check(mag != null and mag.find_child(str(last["rounds"]), true, false) != null, "%s: the magazine's rounds are a node of their own" % id)
	if last.get("hold_open", false):
		_check(row.has("bolt_node") and float(row.get("bolt_travel", 0.0)) > 0.0, "%s: the last shot has a bolt to hold" % id)
	# A shoulder tube reaches further behind the grip than ahead of it: its sights say which way it points.
	if row.get("shoulder_tube", false):
		var rear := root.find_child("sight_rear", true, false) as Node3D
		var front := root.find_child("sight_front", true, false) as Node3D
		_check(rear != null and front != null and front.global_position.z < rear.global_position.z, "%s: the muzzle points down -Z" % id)
	else:
		_check(box.position.z < -absf(box.end.z), "%s: the muzzle points down -Z" % id)
	for mark in ["sight_rear", "sight_front"]:
		_check(root.find_child(mark, true, false) != null, "%s: node %s" % [id, mark])


## Every model file the pack ships, attachments and projectiles included.
func _budget() -> void:
	for file in DirAccess.get_files_at(MODEL_DIR):
		if not file.ends_with(".glb"):
			continue
		var scene := load(MODEL_DIR.path_join(file)) as PackedScene
		_check(scene != null, "%s: loads" % file)
		if scene == null:
			continue
		var root := scene.instantiate()
		var textures := {}
		for node: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
			for s in node.mesh.get_surface_count():
				var material := node.get_active_material(s)
				if material == null:
					continue
				for property in material.get_property_list():
					var value: Variant = material.get(property["name"])
					if value is Texture2D:
						textures[value] = (value as Texture2D).get_size()
		var texels := 0
		var side := 0
		for size: Vector2 in textures.values():
			texels += int(size.x * size.y)
			side = maxi(side, int(maxf(size.x, size.y)))
		var limit := ROUND_SIDE_MAX if file.ends_with("_round.glb") else SIDE_MAX
		_check(side <= limit, "%s: a %d px texture, over %d" % [file, side, limit])
		_check(texels <= TEXELS_MAX, "%s: %.1f million texels" % [file, texels / 1e6])
		_check(_triangles(root) <= TRIANGLES_MAX, "%s: %d triangles" % [file, _triangles(root)])
		root.free()
	_sections += 1


func _attachment_fits() -> void:
	var defs := _Pack.weapons()
	for a in _Attachments.all():
		for def in defs:
			_check(a.fits(def) == a.fits_weapons.has(def.id), "%s on %s" % [a.id, def.id])
	_sections += 1


func _attachment_models() -> void:
	_Attachments.register_art()
	for a in _Attachments.all():
		_check(str(_AttachmentArt.of(a.id).get("path", "")) == a.model, "%s: a rig finds its model" % a.id)
		_check(bool(_AttachmentArt.of(a.id).get("suppressed", false)) == bool(a.params_set.get("suppressed", false)), "%s: a rig draws the suppressed flash when it suppresses" % a.id)
		var scene := load(a.model) as PackedScene
		_check(scene != null, "%s: model loads" % a.id)
		if scene == null:
			continue
		var root := scene.instantiate()
		if _Attachments.row(a.id).get("aim", "") != "":
			_check(root.find_child("*_glass", true, false) != null, "%s: a *_glass mesh to aim through" % a.id)
		root.free()
	_sections += 1


## Each attachment here changes what it says it does on the gun it was made for.
func _effects() -> void:
	var bar := _fitted(&"ww2_bar_m1918a2", &"ww2_bar_m1918a2_stripped")
	if bar:
		_check(bar[1].deploy_ticks < bar[0].deploy_ticks and _Attachments.row(&"ww2_bar_m1918a2_stripped")["hides"] == ["bipod"], "BAR without bipod: quicker, bipod hidden")
	var bren := _fitted(&"ww2_bren_mk2", &"ww2_bren_mk2_drum100")
	if bren:
		_check(bren[1].magazine == 100 and bren[1].reload_ticks > bren[0].reload_ticks, "Bren drum: 100 rounds, slower to change")
	var sten := _fitted(&"ww2_sten_mk2", &"ww2_sten_mk2_bayonet")
	if sten:
		_check(sten[1].params["bash_reach"] > sten[0].params["bash_reach"] and sten[1].params["bash_damage"] > sten[0].params["bash_damage"], "Sten bayonet: a longer, harder bash")
		_check(_Provider.attachments().get_attachment(&"ww2_sten_mk2_suppressor").blocks.has(&"bayonet"), "Sten suppressor: no bayonet with it")
	_sections += 1


func _fitted(weapon: StringName, attachment: StringName) -> Array:
	var bare: GSWeaponDef = null
	for def in _Pack.weapons():
		if def.id == weapon:
			bare = def
	var fit := GSWeaponFitting.make(weapon)
	var a: GSWeaponAttachment = _Provider.attachments().get_attachment(attachment)
	_check(bare != null and a != null and a.fits(bare), "%s: fits %s" % [attachment, weapon])
	if bare == null or a == null:
		return []
	var on: GSWeaponDef = bare.duplicate(true)
	_check(a.apply_to(on).ok, "%s: applies" % attachment)
	return [bare, on]


## As a game takes the pack: through fc-weapons' source, on a stand-in base.
func _registers() -> void:
	# A static method, never a lambda: the source table outlives the scripts, and a lambda freed that late aborts the process at exit.
	_Source.register("fc_weapons_ww2", load("res://addons/fc_weapons_ww2/spawn_provider.gd"), Callable(_Provider, &"weapon_defs"))
	_check(true, "registers")
	_sections += 1


## Every weapon's sound ids resolve to a stream that plays; a weapon whose credits name recordings ships them.
func _sounds() -> void:
	var classes := _Provider.sound_classes()
	var credited := {}
	for row in _Provider.credits():
		if str(row.get("part", "")) == "sound":
			credited[StringName(row["id"])] = true
	for id: StringName in classes:
		for stream: AudioStream in [_Sound.stream(classes[id]), _Sound.dry_stream(id), _Sound.equip_stream(id), _Sound.reload_stream(id, _Sound.RELOAD_OUT), _Sound.reload_stream(id, _Sound.RELOAD_IN)]:
			_check(stream != null and stream.get_length() > 0.0, "%s: its class and handling ids resolve" % id)
		var dir: String = _Sounds.SOUNDS + String(id) + "/"
		var files := Array(DirAccess.get_files_at(dir)).filter(func(file: String) -> bool: return file.ends_with(".ogg"))
		for file: String in files:
			var stream := load(dir + file) as AudioStream
			_check(stream != null and stream.get_length() > 0.0, "%s: %s loads" % [id, file])
		if not credited.has(id):
			continue
		var motion := str(_Art.row(id)["motion"])
		var needed := ["attack_0.ogg", "body_0.ogg", "tail_outdoor_0.ogg", "far_0.ogg"] if motion == "gun" else ["throw.ogg" if motion == "throw" else "swing.ogg"]
		for file: String in needed:
			_check(files.has(file), "%s: ships %s" % [id, file])
		if motion != "gun":
			var use := dir + str(needed[0])
			_check(ResourceLoader.exists(use) and _Sound.stream_for(id, &"") == load(use), "%s: its %s is the one played" % [id, needed[0]])
	_sections += 1


## What leaves the hand or the tube: each launcher flies a rocket of its own, and a fire bottle flies lit.
func _projectiles() -> void:
	for id in _Pack.ids():
		var from := _Pack.row(id)
		var row := _Art.row(id)
		if from["base"] == "launcher":
			AwMissileArt.register_row(id, row.get("reload", {}))
			var rocket := AwMissileArt.build(id)
			_check(rocket != null, "%s: its own rocket" % id)
			if rocket != null:
				rocket.free()
		if from["base"] == "incendiary" and from["category"] == "thrown":
			var bottle := (load(str(row["model"])) as PackedScene).instantiate()
			var flame := bottle.find_child("Flame", true, false) as CPUParticles3D
			_check(flame != null and flame.emitting and (flame.mesh.surface_get_material(0) as StandardMaterial3D).albedo_texture != null, "%s: a flame at the rag" % id)
			bottle.free()
	_sections += 1


## The cues fc-weapons lets a pack override (level 96): each weapon that has one ships it and it is the one registered.
func _overrides() -> void:
	var sound: Script = load("res://addons/fc_weapons/view/aw_weapon_sound.gd")
	var grenade: Script = load(_Sounds.GRENADE)
	var cues := {
		&"ww2_mk2_grenade": &"pin_pull", &"ww2_stielhandgranate": &"pin_pull", &"ww2_molotov": &"pin_pull",
		&"ww2_trench_knife": &"hit", &"ww2_entrenching_spade": &"hit",
		&"ww2_sten_mk2": &"suppressed", &"ww2_m3_greasegun": &"suppressed",
		&"ww2_m1_garand": &"reload_out",
	}
	for id: StringName in cues:
		var path := "%s%s/%s.ogg" % [_Sounds.SOUNDS, id, cues[id]]
		_check(ResourceLoader.exists(path) and sound.call(&"override_for", id, cues[id]) == load(path), "%s: its %s is the one heard" % [id, cues[id]])
	for id: StringName in [&"ww2_mk2_grenade", &"ww2_stielhandgranate", &"ww2_molotov", &"ww2_bazooka_m1", &"ww2_panzerschreck"]:
		var first: AudioStream = grenade.call(&"stream", id, 0)
		_check(grenade.call(&"count", id) == 3 and first == load("%s%s/blast_0.ogg" % [_Sounds.SOUNDS, id]), "%s: detonates with its own takes" % id)
	var fire := grenade.call(&"fire_loop", &"ww2_molotov") as AudioStreamOggVorbis
	_check(fire != null and fire.loop, "the molotov's fire loops")
	_sections += 1


func _bounds(root: Node3D) -> AABB:
	var out := AABB()
	var first := true
	for mesh: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		var box := mesh.global_transform * mesh.get_aabb()
		out = box if first else out.merge(box)
		first = false
	return out


func _triangles(root: Node) -> int:
	var out := 0
	for node: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		for s in node.mesh.get_surface_count():
			out += node.mesh.surface_get_array_index_len(s) / 3
	return out
