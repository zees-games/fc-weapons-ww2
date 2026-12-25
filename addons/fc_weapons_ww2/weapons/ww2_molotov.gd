extends RefCounted

## Breaks on the first thing it hits and leaves a fire.

const ROW := {
	"id": &"ww2_molotov",
	"name": "Molotov Cocktail",
	"category": "thrown",
	"base": "incendiary",
	"kg": 1.0,
	"params": {"effect_radius": 3.0},
	"tuning": {"speed": 16.0, "min_speed": 16.0},
	"sound": "incendiary",
	"art": {
		# The bottle with its rag alight.
		"model": "res://addons/fc_weapons_ww2/assets/models/ww2_molotov_lit.tscn",
		"world_scale": 1.0,
		"world_offset": Vector3(-0.016, -0.03, -0.05),
		"world_rotation": Vector3(57.2, 30.2, 42.5),
		"hands_life": 1.0,
		"view": {"hold": Vector3(0.17, -0.1, -0.36)},
	},
}
