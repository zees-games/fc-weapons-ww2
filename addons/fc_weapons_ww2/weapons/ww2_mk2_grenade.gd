extends RefCounted

## 4.5 s fuse, cookable; fragments.

const ROW := {
	"id": &"ww2_mk2_grenade",
	"name": "Mk 2 Grenade",
	"category": "thrown",
	"base": "frag",
	"kg": 0.6,
	"def": {"charge_ticks": 288},
	"params": {"fuse_ticks": 288},
	"tuning": {"splash_radius": 5.2, "splash_damage": 115.0, "speed": 19.0, "min_speed": 19.0},
	"sound": "frag",
	"art": {
		"world_scale": 1.0,
		"world_offset": Vector3(-0.016, -0.01, -0.05),
		"world_rotation": Vector3(57.2, 30.2, 42.5),
		"hands_life": 1.0,
		"view": {"hold": Vector3(0.17, -0.1, -0.36)},
	},
}
