extends SceneTree

## Draws the README's weapon sheets, docs/shots/<category>.jpg: every weapon's model side on, muzzle to the right.
## Reads only the models and each weapon's ROW, so it needs no addons and no import:
##   d=$(mktemp -d); touch $d/project.godot
##   xvfb-run -a timeout 300 godot --path $d --audio-driver Dummy --rendering-driver opengl3 --script "$PWD/tools/render_shots.gd" -- "$PWD"

const CELL := Vector2i(480, 260)
const COLUMNS := 3
const BACKGROUND := Color("9fb4cc")


func _initialize() -> void:
	var root_dir := OS.get_cmdline_user_args()[0]
	# Nodes are only in the tree, and have global transforms, once a frame has run.
	await process_frame
	var pack := root_dir.path_join("addons/fc_weapons_ww2")
	var stage := _stage()
	var groups := _groups(pack.path_join("weapons"))
	var out := root_dir.path_join("docs/shots")
	DirAccess.make_dir_recursive_absolute(out)
	FileAccess.open(out.path_join(".gdignore"), FileAccess.WRITE).close()
	for group: String in groups:
		var rows: Array = groups[group]
		var sheet := Image.create(CELL.x * COLUMNS, CELL.y * ceili(rows.size() / float(COLUMNS)), false, Image.FORMAT_RGB8)
		sheet.fill(BACKGROUND)
		for i in rows.size():
			var shot: Image = await _shoot(stage, pack.path_join("assets/models/%s.glb" % rows[i]["id"]), rows[i]["name"])
			if shot == null:
				quit(1)
				return
			sheet.blit_rect(shot, Rect2i(Vector2i.ZERO, CELL), Vector2i(i % COLUMNS, i / COLUMNS) * CELL)
		sheet.save_jpg(out.path_join(group + ".jpg"), 0.88)
		print("RESULT %s: %d weapons" % [group, rows.size()])
	quit()


## The offscreen view with its lights; returns its viewport, camera and name label.
func _stage() -> Dictionary:
	var view := SubViewport.new()
	view.size = CELL
	view.own_world_3d = true
	view.msaa_3d = Viewport.MSAA_4X
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = BACKGROUND
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.8, 0.8, 0.84)
	view.add_child(env)
	for turn: Array in [[Vector3(-35, 55, 0), 1.2], [Vector3(-20, 130, 0), 0.6]]:
		var sun := DirectionalLight3D.new()
		sun.rotation_degrees = turn[0]
		sun.light_energy = turn[1]
		view.add_child(sun)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.rotation_degrees = Vector3(0, 90, 0)
	view.add_child(camera)
	var label := Label.new()
	label.position = Vector2(12, 8)
	label.add_theme_font_size_override("font_size", 22)
	label.add_theme_color_override("font_outline_color", Color.BLACK)
	label.add_theme_constant_override("outline_size", 6)
	view.add_child(label)
	return {"view": view, "camera": camera, "label": label}


## Each sheet's ROWs, in file order.
func _groups(folder: String) -> Dictionary:
	var groups := {}
	var files := Array(DirAccess.get_files_at(folder))
	files.sort()
	for file: String in files:
		if not file.ends_with(".gd"):
			continue
		var script := GDScript.new()
		script.source_code = FileAccess.get_file_as_string(folder.path_join(file))
		script.reload()
		var row: Dictionary = script.get_script_constant_map()["ROW"]
		var group: String = {"sidearm": "sidearms", "primary": "primaries", "heavy": "heavy"}.get(row["category"], "melee-thrown")
		if not groups.has(group):
			groups[group] = []
		groups[group].append(row)
	return groups


## One cell: the model at `path` framed side on; null when it cannot be read.
func _shoot(stage: Dictionary, path: String, title: String) -> Image:
	var document := GLTFDocument.new()
	var state := GLTFState.new()
	if document.append_from_file(path, state) != OK:
		push_error("no model at %s" % path)
		return null
	var view: SubViewport = stage["view"]
	var camera: Camera3D = stage["camera"]
	var model: Node3D = document.generate_scene(state)
	view.add_child(model)
	var box := _bounds(model)
	camera.position = box.get_center() + Vector3(5, 0, 0)
	# Orthographic size is the view's height: fit both the length and the height with a margin.
	camera.size = maxf(box.size.z * CELL.y / CELL.x, box.size.y) * 1.3
	stage["label"].text = title
	for frame in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	var shot := view.get_texture().get_image()
	shot.convert(Image.FORMAT_RGB8)
	view.remove_child(model)
	model.free()
	return shot


func _bounds(node: Node) -> AABB:
	var box := AABB()
	var first := true
	for mesh: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		if not mesh.is_visible_in_tree():
			continue
		var part := mesh.global_transform * mesh.get_aabb()
		box = part if first else box.merge(part)
		first = false
	return box
