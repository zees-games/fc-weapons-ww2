extends RefCounted

## Knuckle-guard fighting knife.

const ROW := {
	"id": &"ww2_trench_knife",
	"name": "Mark I Trench Knife",
	"category": "melee",
	"base": "knife",
	"kg": 0.45,
	"damage": 50,
	"rpm": 140,
	"range": 1.9,
	"sound": "knife",
	"art": {
		"world_scale": 1.0,
		"world_offset": Vector3(0.014, -0.014, -0.041),
		"world_rotation": Vector3(130, 0, 0),
		"world_matte": 0.2,
		"hands_life": 0.65,
		"grip_socket": Vector3(0, 0, 0),
		"hand_axis": Vector3(0, 0.86, -0.51),
		"view": {"rot": Vector3(4.8, -130.8, -76.1), "scale": 0.52, "hold": Vector3(0.15, -0.14, -0.4)},
	},
}
