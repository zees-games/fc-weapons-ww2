extends RefCounted

## The art row of each weapon for a host's rig ([AwArtDress] reads it): the row's own `art` over the defaults of its category,
## with the model at assets/models/<id>.glb.

const _Pack := preload("ww2_pack.gd")
const MODELS := "assets/models/"

const VIEW := {
	&"sidearm": {"hold": Vector3(0.14, -0.13, -0.32), "rot": Vector3(0.0, 5.0, 4.0), "scale": 1.15, "zoom": 0.9},
	&"primary": {"hold": Vector3(0.14, -0.08, -0.44), "rot": Vector3(0.0, 4.0, 6.0), "scale": 0.7, "zoom": 0.8},
	&"heavy": {"hold": Vector3(0.16, -0.09, -0.48), "rot": Vector3(0.0, 4.0, 6.0), "scale": 0.6, "zoom": 0.8},
}
const MOTION := {&"melee": "melee", &"thrown": "throw"}


static func model_path(id: StringName) -> String:
	return _Pack.own_path(MODELS + String(id) + ".glb")


static func rows() -> Dictionary:
	var out := {}
	for id in _Pack.ids():
		out[id] = row(id)
	return out


static func row(id: StringName) -> Dictionary:
	var from := _Pack.row(id)
	var category := StringName(from["category"])
	var out: Dictionary = (from.get("art", {}) as Dictionary).duplicate(true)
	if not out.has("model"):
		out["model"] = model_path(id)
	out["model"] = _Pack.own_path(str(out["model"]))
	var reload: Dictionary = out.get("reload", {})
	if reload.has("round"):
		reload["round"] = _Pack.own_path(str(reload["round"]))
	if not out.has("motion"):
		out["motion"] = MOTION.get(category, "gun")
	var view: Dictionary = (VIEW.get(category, {}) as Dictionary).duplicate()
	view.merge(out.get("view", {}), true)
	out["view"] = view
	return out
