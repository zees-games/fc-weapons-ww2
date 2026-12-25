extends RefCounted

## 2.36 in rocket tube, loaded from the rear.

const ROW := {
	"id": &"ww2_bazooka_m1",
	"name": "M1 Bazooka",
	"category": "heavy",
	"base": "launcher",
	"reload": 4.5,
	"reserve": 6,
	"kg": 5.9,
	"damage": 32,
	"range": 260,
	"tuning": {"speed": 50.0, "min_speed": 50.0, "splash_radius": 4.5, "splash_damage": 90.0},
	"sound": "launcher",
	"art": {
		"muzzle": 0.49,
		"muzzle_offset": Vector3(0, 0.058, 0),
		"support_grip": Vector3(0, -0.04, -0.26),
		"shoulder_tube": true,
		"world_offset": Vector3(0.02, -0.063, -0.045),
		"world_rotation": Vector3(0, 6, 0),
		"ejects": false,
		"hands_life": 1.0,
		"reload": {"style": "rear_tube", "round": "res://addons/fc_weapons_ww2/assets/models/ww2_bazooka_m1_round.glb", "round_length": 0.379, "prop_real": true, "eject": "none", "bores": [[0, 0.058, 0]], "anchors": {"rear": [0, 0.058, 0.88], "breech": [0, 0.058, 0.96], "pouch": [-0.14, -0.34, 0.1]}},
		"view": {"aim_keep": 0.1, "relief": 0.55, "pull_min": 0.9, "hold": Vector3(-0.03, -0.17, -0.8), "scale": 0.65, "aim": Vector3(0.052, -0.122, -0.37)},
	},
}
