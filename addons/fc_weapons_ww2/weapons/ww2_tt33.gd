extends RefCounted

## Soviet 7.62x25 pistol: flat and fast, eight rounds.

const ROW := {
	"id": &"ww2_tt33",
	"name": "TT-33",
	"category": "sidearm",
	"base": "pistol",
	"fire": "semi",
	"rpm": 400,
	"damage": 23,
	"magazine": 8,
	"reserve": 64,
	"reload": 2.0,
	"kg": 0.85,
	"spread": [0.3, 1.5, 4.0, 0.5],
	"recoil": [0.58, 0.18],
	"range": 130,
	"sound": "pistol",
	"art": {"muzzle": 0.161, "muzzle_offset": Vector3(0.0, 0.0562, 0.0), "hands": 2, "measured_grip": true, "mag_node": "magazine", "bolt_node": "slide", "bolt_travel": 0.03, "cycle_style": "slide", "cycle_time": 0.09, "grip_socket": Vector3(-0.012, 0.002, 0.004), "support_grip": Vector3(-0.028, -0.004, -0.004), "hand_grip": {"curl": 70.0, "support_curl": 60.0, "support": "side"}, "forearm_scale": 0.85, "reload": {"style": "pistol"}, "view": {"aim": Vector3(0.0, -0.074, -0.306)}},
}
