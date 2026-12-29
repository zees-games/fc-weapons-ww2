extends SceneTree

## Draws one side view per weapon and attachment (muzzle to the right) into screenshots/<id>.png, on a real GPU:
##   bash tools/render_shots.sh               (then, for the README's docs/shots/<id>.jpg:)
##   for f in screenshots/*.png; do magick "$f" -quality 86 -strip "docs/shots/$(basename "${f%.png}").jpg"; done
## Reads only the models and each weapon's ROW, so it needs no addons and no import.

const CELL := Vector2i(480, 260)
const BACKGROUND := Color("9fb4cc")


func _initialize() -> void:
	var root_dir := OS.get_cmdline_user_args()[0]
	# Nodes are only in the tree, and have global transforms, once a frame has run.
	await process_frame
	var pack := root_dir.path_join("addons/fc_weapons_ww2")
	var stage := _stage()
	var out := root_dir.path_join("screenshots")
	DirAccess.make_dir_recursive_absolute(out)
	FileAccess.open(out.path_join(".gdignore"), FileAccess.WRITE).close()
	var files: Array[String] = []
	for dir: String in ["weapons", "attachments"]:
		var found := Array(DirAccess.get_files_at(pack.path_join(dir)))
		found.sort()
		for file: String in found:
			if file.ends_with(".gd"):
				files.append(dir.path_join(file))
	for file: String in files:
		var script := GDScript.new()
		script.source_code = FileAccess.get_file_as_string(pack.path_join(file))
		script.reload()
		var id: String = script.get_script_constant_map()["ROW"]["id"]
		var shot: Image = await _shoot(stage, pack.path_join("assets/models/%s.glb" % id))
		if shot == null:
			quit(1)
			return
		shot.save_png(out.path_join(id + ".png"))
		print("RESULT %s" % id)
	quit()


## The offscreen view with its lights; returns its viewport and camera.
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
	return {"view": view, "camera": camera}


## One cell: the model at `path` framed side on; null when it cannot be read.
func _shoot(stage: Dictionary, path: String) -> Image:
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
