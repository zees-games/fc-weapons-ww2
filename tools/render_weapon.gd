extends SceneTree

## Draws the sheets tools/render_weapon.sh describes, through the same rigs a game uses.

const CELL := Vector2i(480, 270)
## The last shot is judged at the action: this part of the frame (shares), drawn large enough to see the bolt.
const LAST_CELL := Vector2i(640, 360)
const LAST_FRAME := Vector2i(3840, 2160)
const LAST_PART := Rect2(0.55, 0.42, 0.45, 0.45)
const HELD := Vector2i(480, 360)
const STEP := 1.0 / 60.0
const RELOAD_SECONDS := 3.0
## A blade is shown through its swing and a throwable through its wind-up and throw, seconds after the start.
const MELEE_MODES: Array = [["fp", 0.0], ["swing", 0.06], ["swing", 0.14], ["swing", 0.22], ["swing", 0.34], ["inspect", 0.8], ["inspect", 1.6]]
const THROW_MODES: Array = [["fp", 0.0], ["windup", 0.3], ["windup", 1.0], ["throw", 0.06], ["throw", 0.14], ["throw", 0.24], ["throw", 0.5]]
const MODES: Array = [["fp", 0.0], ["ads", 0.0], ["sight", 0.0], ["reload", 0.15], ["reload", 0.35], ["reload", 0.55], ["reload", 0.8]]

## A gun with a bolt: a shot with rounds left, the shot that empties it, then a reload from empty (share of it).
const LAST_MODES: Array = [["shot", 0.5], ["shot", 0.017], ["shot", 0.034], ["shot", 0.2], ["empty", 0.05], ["empty", 0.12], ["empty", 0.25],
	["empty", 1.0], ["refill", 0.4], ["refill", 0.6], ["refill", 0.75], ["refill", 0.95]]


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var out := ProjectSettings.globalize_path("res://" + args[0])
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	_light()
	AwWeaponPose.breathing = false
	# Loaded here: the global classes the pack names are known only once the tree runs.
	var pack: Script = load("res://addons/fc_weapons_ww2/ww2_pack.gd")
	var provider: Script = load("res://addons/fc_weapons_ww2/spawn_provider.gd")
	var rows: Dictionary = provider.art_rows()
	var attachments: GSWeaponAttachments = provider.attachments()
	for def: GSWeaponDef in pack.weapons({}, false):
		if args.size() > 1 and not args.slice(1).has(String(def.id)):
			continue
		var fits: Array[GSWeaponFitting] = [GSWeaponFitting.make(def.id)]
		var names: Array[String] = ["bare"]
		var choices := attachments.choices_for(def)
		for mount: StringName in choices:
			for id: StringName in choices[mount]:
				var fit := GSWeaponFitting.make(def.id)
				fit.fit(mount, id)
				fits.append(fit)
				names.append(String(id))
		await _view_sheet(def, rows[def.id], fits, out)
		await _held_sheet(def, rows[def.id], fits, out)
		if rows[def.id].has("bolt_node"):
			await _last_sheet(def, rows[def.id], fits[0], out)
		print("RESULT %s: %s" % [def.id, ", ".join(names)])
	quit()


func _light() -> void:
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color.html("8cadd1")
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.75, 0.75, 0.8)
	root.add_child(env)
	for turn: Array in [[Vector3(-40, 60, 0), 1.0], [Vector3(-25, -110, 0), 0.5]]:
		var sun := DirectionalLight3D.new()
		sun.rotation_degrees = turn[0]
		sun.light_energy = turn[1]
		root.add_child(sun)
	root.msaa_3d = Viewport.MSAA_4X


func _art(def: GSWeaponDef, row: Dictionary) -> AwWeaponVisual:
	var art := AwWeaponVisual.make(def.id)
	AwArtDress.apply(art, row)
	return art


func _view_sheet(def: GSWeaponDef, row: Dictionary, fits: Array[GSWeaponFitting], out: String) -> void:
	var motion := String(row.get("motion", "gun"))
	var modes: Array = MELEE_MODES if motion == "melee" else THROW_MODES if motion == "throw" else MODES
	var sheet := Image.create(CELL.x * modes.size(), CELL.y * fits.size(), false, Image.FORMAT_RGB8)
	for i in fits.size():
		for k in modes.size():
			var img: Image = await _view_shot(def, row, fits[i], modes[k][0], modes[k][1])
			sheet.blit_rect(img, Rect2i(Vector2i.ZERO, CELL), Vector2i(k, i) * CELL)
	sheet.save_png("%s/%s-fp.png" % [out, def.id])


func _last_sheet(def: GSWeaponDef, row: Dictionary, fit: GSWeaponFitting, out: String) -> void:
	var across := 4
	var sheet := Image.create(LAST_CELL.x * across, LAST_CELL.y * ceili(LAST_MODES.size() / float(across)), false, Image.FORMAT_RGB8)
	for k in LAST_MODES.size():
		var img: Image = await _view_shot(def, row, fit, LAST_MODES[k][0], LAST_MODES[k][1])
		sheet.blit_rect(img, Rect2i(Vector2i.ZERO, LAST_CELL), Vector2i(k % across, k / across) * LAST_CELL)
	sheet.save_png("%s/%s-last.png" % [out, def.id])
	for k in LAST_MODES.size():
		var img: Image = await _view_shot(def, row, fit, LAST_MODES[k][0], LAST_MODES[k][1], true)
		sheet.blit_rect(img, Rect2i(Vector2i.ZERO, LAST_CELL), Vector2i(k % across, k / across) * LAST_CELL)
	sheet.save_png("%s/%s-action.png" % [out, def.id])


## Turns [param cam] on the bolt's place at rest, from the gun's right and above, where its travel shows.
func _watch_bolt(cam: Camera3D, bolt: Node3D, rest: Vector3) -> void:
	var middle := (bolt as MeshInstance3D).get_aabb().get_center() if bolt is MeshInstance3D else Vector3.ZERO
	var at := (bolt.get_parent() as Node3D).global_transform * (rest + bolt.basis * middle)
	cam.look_at_from_position(at + Vector3(0.26, 0.2, 0.1), at, Vector3.UP)


## Fires with [param left] rounds after the shot, then runs [param seconds]; the thrown part flies in [param fx].
func _fire(view: AwViewModel, fx: AwShotFx, left: int, seconds: float) -> void:
	view.on_reload(0.0, 0.0, left + 1)
	view.part_thrown.connect(func(part: Node3D, velocity: Vector3, spin: Vector3) -> void:
		fx.play_part(part, view.eject_transform(), velocity, spin, view.eject_scale()))
	var shot := GSWeaponOutcome.of(GSWeaponOutcome.KIND_SHOT)
	shot.used = true
	view.on_used(shot)
	view.on_reload(0.0, 0.0, left)
	for i in ceili(seconds / STEP):
		view.advance(STEP)
		fx._process(STEP)


func _view_shot(def: GSWeaponDef, row: Dictionary, fit: GSWeaponFitting, mode: String, at: float, side: bool = false) -> Image:
	var close := mode in ["shot", "empty", "refill"]
	root.size = Vector2i(1920, 1080) if mode == "sight" else LAST_FRAME if close else CELL * 2
	var cam := Camera3D.new()
	cam.position = Vector3(0, 1.6, 0)
	cam.fov = 80.0
	root.add_child(cam)
	cam.current = true
	var view := AwViewModel.new()
	view.hands_fov = 55.0
	view.process_mode = Node.PROCESS_MODE_DISABLED
	cam.add_child(view)
	var rules := AwAdsRules.new()
	rules.set_def_row(def.id, def.params.get("ads"))
	view.ads_rules = rules
	view.equip(_art(def, row))
	view.set_fitting(fit)
	view.aim(mode == "ads" or mode == "sight")
	for i in 90:
		view.advance(STEP)
	var bolt := view.find_child(String(row.get("bolt_node", "")), true, false) as Node3D if side else null
	var rest := bolt.position if bolt else Vector3.ZERO
	if mode == "reload":
		view.on_reload_begin(0, def.magazine, 0.0, RELOAD_SECONDS)
		for i in ceili(at * RELOAD_SECONDS / STEP):
			view.on_reload(i * STEP / RELOAD_SECONDS)
			view.advance(STEP)
	var fx := AwShotFx.new()
	fx.process_mode = Node.PROCESS_MODE_DISABLED
	root.add_child(fx)
	if mode == "shot":
		_fire(view, fx, 3, at)
	elif mode == "empty":
		_fire(view, fx, 0, at)
	elif mode == "refill":
		_fire(view, fx, 0, 2.0)
		view.on_reload_begin(0, def.magazine, 0.0, RELOAD_SECONDS)
		for i in ceili(at * RELOAD_SECONDS / STEP):
			view.on_reload(i * STEP / RELOAD_SECONDS, 0.0, 0)
			view.advance(STEP)
	if mode == "swing":
		view.on_swing()
	elif mode == "throw":
		view.on_windup(1.0)
		for i in 30:
			view.advance(STEP)
		view.on_throw()
	elif mode == "inspect":
		view.inspect()
	if mode in ["swing", "throw", "inspect", "windup"]:
		for i in ceili((0.5 if mode == "windup" else at) / STEP):
			if mode == "windup":
				view.on_windup(at)
			view.advance(STEP)
	cam.fov = 80.0 * view.aim_fov_scale()
	var watcher := Camera3D.new()
	root.add_child(watcher)
	if bolt:
		watcher.fov = 55.0
		watcher.near = 0.01
		_watch_bolt(watcher, bolt, rest)
		watcher.current = true
	var img := await _grab()
	watcher.queue_free()
	if side:
		img.resize(LAST_CELL.x, LAST_CELL.y, Image.INTERPOLATE_LANCZOS)
	elif mode == "sight":
		img = img.get_region(Rect2i((img.get_size() - CELL) / 2, CELL))
	elif close:
		img = img.get_region(Rect2i(Rect2(LAST_PART.position * Vector2(LAST_FRAME), LAST_PART.size * Vector2(LAST_FRAME))))
		img.resize(LAST_CELL.x, LAST_CELL.y, Image.INTERPOLATE_LANCZOS)
	else:
		img.resize(CELL.x, CELL.y, Image.INTERPOLATE_LANCZOS)
	cam.queue_free()
	fx.queue_free()
	await process_frame
	return img


func _held_sheet(def: GSWeaponDef, row: Dictionary, fits: Array[GSWeaponFitting], out: String) -> void:
	root.size = HELD * 2
	var figure := GSHumanoidFigure.new()
	root.add_child(figure)
	figure.build(GSHumanoidLook.stock(1), 1.8)
	var motion := String(row.get("motion", "gun"))
	figure.set_hold(GSHumanoidFigure.Hold.MELEE if motion == "melee" else GSHumanoidFigure.Hold.NONE if motion == "throw" else GSHumanoidFigure.Hold.GUN)
	var held := AwWorldModel.new()
	held.sounds = false
	held.effects = false
	held._own_tick = true
	held.attach_to(figure)
	held.equip(_art(def, row))
	held.set_ticking(false)
	held.set_process(false)
	var cam := Camera3D.new()
	root.add_child(cam)
	cam.current = true
	await _settle(figure, held, 60)
	var sheet := Image.create(HELD.x * 4, HELD.y * fits.size(), false, Image.FORMAT_RGB8)
	for i in fits.size():
		held.set_fitting(fits[i])
		await _settle(figure, held, 4)
		var frame := held.global_transform.orthonormalized()
		var box := _bounds(held, frame)
		var centre := frame * box.get_center()
		var tall := maxf(box.size.y * 1.3, box.size.z * 1.12 * HELD.y / HELD.x)
		var views: Array = [[frame.basis.x, frame.basis.y], [-frame.basis.x, frame.basis.y], [frame.basis.y, -frame.basis.x]]
		for v in views.size():
			cam.projection = Camera3D.PROJECTION_ORTHOGONAL
			cam.size = tall
			cam.near = 0.01
			cam.look_at_from_position(centre + (views[v][0] as Vector3) * 0.32, centre, views[v][1])
			await _paste(sheet, Vector2i(v, i))
		cam.projection = Camera3D.PROJECTION_PERSPECTIVE
		cam.fov = 35.0
		cam.look_at_from_position(centre + (-frame.basis.z + frame.basis.x * 0.85 + Vector3.UP * 0.25).normalized() * 2.6, centre, Vector3.UP)
		await _paste(sheet, Vector2i(3, i))
	sheet.save_png("%s/%s-held.png" % [out, def.id])
	cam.queue_free()
	figure.queue_free()
	await process_frame


func _bounds(held: Node3D, frame: Transform3D) -> AABB:
	var box := AABB()
	var first := true
	for mesh: MeshInstance3D in held.find_children("*", "MeshInstance3D", true, false):
		if mesh.mesh == null or mesh.top_level or not mesh.is_visible_in_tree():
			continue
		var b := (frame.affine_inverse() * mesh.global_transform) * mesh.get_aabb()
		box = b if first else box.merge(b)
		first = false
	return box


func _settle(figure: GSHumanoidFigure, held: AwWorldModel, frames: int) -> void:
	for i in frames:
		held.advance(STEP)
		figure.animate(0.0, STEP)
		await process_frame


func _paste(sheet: Image, cell: Vector2i) -> void:
	var img := await _grab()
	img.resize(HELD.x, HELD.y, Image.INTERPOLATE_LANCZOS)
	sheet.blit_rect(img, Rect2i(Vector2i.ZERO, HELD), cell * HELD)


func _grab() -> Image:
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	img.convert(Image.FORMAT_RGB8)
	return img
