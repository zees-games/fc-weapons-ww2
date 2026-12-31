extends "res://tools/weapon_lab.gd"

## Films this pack's weapons in Fatal Contact, on a real lit map, and dumps the numbers the game registers for them.
## Runs inside a Fatal Contact checkout with this pack linked at addons/fc_weapons_ww2: copy this file and media_shot.sh into its tools/.

const Roles := preload("../game/fc_weapon_roles.gd")
const PACK := "fc_weapons_ww2"
const CLIPS: PackedStringArray = ["draw", "fire", "ads", "reload_empty", "inspect"]
const MELEE_CLIPS: PackedStringArray = ["draw", "fire", "inspect"]
const THROWN_CLIPS: PackedStringArray = ["draw", "fire", "inspect"]


func _initialize() -> void:
	var packs: Array = [PACK]
	Roles.force_packs = packs
	super()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	out_dir = _arg(args, "--out", "screenshots/media")
	fps = 30
	DirAccess.make_dir_recursive_absolute(out_dir)
	await _wait(16.0)
	var gate: Variant = client.get("gate")
	for i in 240:
		if gate == null or (gate as Object).call(&"is_open"):
			break
		await _wait(0.5)
	_build_lab()
	await _wait(1.0)
	var me = client.get("player")
	var ids: Array = []
	for k: StringName in me.arsenal.catalogue.ids():
		if str(k).begins_with("ww2_"):
			ids.append(str(k))
	ids.sort()
	_dump_specs(me, ids)
	var only := _arg(args, "--only", "")
	if only != "":
		ids = Array(only.split(","))
	for id_s: String in ids:
		var id := StringName(id_s)
		var def: GSWeaponDef = me.arsenal.catalogue.get_def(id)
		if def == null:
			print("MEDIA %s: not registered" % id)
			continue
		var wdir := "%s/%s" % [out_dir, id]
		DirAccess.make_dir_recursive_absolute(wdir + "/_frames")
		_manifest = {"id": id_s, "fp": {}}
		var anims: PackedStringArray = CLIPS
		if def.slot == 1:
			anims = MELEE_CLIPS
		elif def.slot == 4:
			anims = THROWN_CLIPS
		var asked := _arg(args, "--anims", "")
		if asked != "":
			anims = asked.split(",")
		await _first_person(id, def, wdir, anims)
		print("MEDIA %s %s" % [id, JSON.stringify(_manifest["fp"])])
	print("MEDIA: %d weapons, %d frames" % [ids.size(), _frames_saved])
	quit(0 if not ids.is_empty() else 1)


## PNG, because only PNGs come back from a GPU box; 640 wide is the largest size the pages use.
func _save_frame(d: String, i: int, _vp: Viewport = null) -> void:
	await process_frame
	await RenderingServer.frame_post_draw
	# Every other frame: the GIFs play at 15 fps.
	if i % 2 == 1:
		return
	var image := root.get_viewport().get_texture().get_image()
	image.resize(640, 360, Image.INTERPOLATE_LANCZOS)
	var _e := image.save_png("%s/f_%03d.png" % [d, i])
	_frames_saved += 1


## The frames are the output; the lab's contact strips are not needed.
func _finish_clip(_wdir: String, _key: String, _count: int) -> void:
	pass


## The match's own map, lighting and weapon view; only the screen layers go.
func _build_lab() -> void:
	var me = client.get("player")
	me.health.invulnerable = true
	_hide_ui()


## Every stored property of each registered definition, so the pages quote what the game runs.
func _dump_specs(me, ids: Array) -> void:
	var out := {"tick_rate": Engine.physics_ticks_per_second, "weapons": {}}
	for id_s: String in ids:
		var def: GSWeaponDef = me.arsenal.catalogue.get_def(StringName(id_s))
		var row := {}
		for p in def.get_property_list():
			if int(p["usage"]) & PROPERTY_USAGE_SCRIPT_VARIABLE:
				var v: Variant = def.get(p["name"])
				if v is Array:
					v = (v as Array).map(func(x: Variant) -> Variant: return _plain(x))
				row[p["name"]] = _plain(v)
		out["weapons"][id_s] = row
	print("MEDIA_SPECS " + JSON.stringify(out))


func _plain(v: Variant) -> Variant:
	if v is Resource:
		var row := {}
		for p in (v as Resource).get_property_list():
			if int(p["usage"]) & PROPERTY_USAGE_SCRIPT_VARIABLE:
				var inner: Variant = (v as Resource).get(p["name"])
				row[p["name"]] = str(inner) if inner is Object else inner
		return row
	return str(v) if v is Object else v
