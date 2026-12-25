extends RefCounted

## German toggle-lock 9 mm pistol: accurate, eight rounds, takes the 32-round snail drum.

const ROW := {
	"id": &"ww2_luger_p08",
	"name": "Luger P08",
	"category": "sidearm",
	"base": "pistol",
	"fire": "semi",
	"rpm": 380,
	"damage": 22,
	"magazine": 8,
	"reserve": 64,
	"reload": 2.3,
	"kg": 0.87,
	"spread": [0.25, 1.4, 3.8, 0.45],
	"recoil": [0.5, 0.14],
	"range": 120,
	"mounts": ["magazine"],
	"sound": "pistol",
	"art": {"muzzle": 0.184, "muzzle_offset": Vector3(0.0, 0.0708, 0.0), "hands": 2, "measured_grip": true, "mag_node": "magazine", "bolt_node": "slide", "bolt_travel": 0.03, "cycle_style": "slide", "cycle_time": 0.09, "grip_socket": Vector3(-0.012, 0.002, 0.004), "support_grip": Vector3(-0.028, -0.004, -0.004), "hand_grip": {"curl": 70.0, "support_curl": 60.0, "support": "side"}, "forearm_scale": 0.85, "reload": {"style": "pistol"}, "view": {"aim": Vector3(0.0, -0.087, -0.306)}},
}
