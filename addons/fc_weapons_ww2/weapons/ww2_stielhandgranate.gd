extends RefCounted

## 4.5 s fuse; thrown further than the Mk 2, less fragment reach.

const ROW := {
	"id": &"ww2_stielhandgranate",
	"name": "Stielhandgranate 24",
	"category": "thrown",
	"base": "frag",
	"kg": 0.6,
	"def": {"charge_ticks": 288},
	"params": {"fuse_ticks": 288},
	"tuning": {"splash_radius": 4.8, "splash_damage": 105.0, "speed": 22.0, "min_speed": 22.0},
	"sound": "frag",
	"art": {
		"world_scale": 1.0,
		"world_offset": Vector3(-0.016, -0.03, -0.05),
		"world_rotation": Vector3(57.2, 30.2, 42.5),
		"hands_life": 1.0,
		"view": {"hold": Vector3(0.17, -0.1, -0.36)},
	},
}
