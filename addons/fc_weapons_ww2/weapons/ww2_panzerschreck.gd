extends RefCounted

## 88 mm rocket tube with its blast shield: heavier and harder hitting than the bazooka.

const ROW := {
	"id": &"ww2_panzerschreck",
	"name": "Panzerschreck",
	"category": "heavy",
	"base": "launcher",
	"reload": 5.5,
	"reserve": 4,
	"kg": 11.0,
	"damage": 40,
	"range": 260,
	"tuning": {"speed": 60.0, "min_speed": 60.0, "splash_radius": 5.5, "splash_damage": 105.0},
	"sound": "launcher",
	"art": {
		"muzzle": 0.7,
		"muzzle_offset": Vector3(0, 0.066, 0),
		"support_grip": Vector3(0, 0, -0.25),
		"shoulder_tube": true,
		"world_offset": Vector3(0.02, -0.063, -0.045),
		"world_rotation": Vector3(0, 6, 0),
		"ejects": false,
		"hands_life": 1.0,
		"reload": {"style": "rear_tube", "round": "res://addons/fc_weapons_ww2/assets/models/ww2_panzerschreck_round.glb", "round_length": 0.633, "prop_real": true, "eject": "none", "bores": [[0, 0.066, 0]], "anchors": {"rear": [0, 0.066, 0.93], "breech": [0, 0.066, 1.01], "pouch": [-0.14, -0.34, 0.1]}},
		"view": {"aim_keep": 0.1, "relief": 0.55, "pull_min": 0.9, "hold": Vector3(-0.03, -0.17, -0.8), "scale": 0.65, "aim": Vector3(0.089, -0.14, -0.11)},
	},
}
