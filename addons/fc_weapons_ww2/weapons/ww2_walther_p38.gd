extends RefCounted

## German 9 mm service pistol.

const ROW := {
	"id": &"ww2_walther_p38",
	"name": "Walther P38",
	"category": "sidearm",
	"base": "pistol",
	"fire": "semi",
	"rpm": 380,
	"damage": 22,
	"magazine": 8,
	"reserve": 64,
	"reload": 2.1,
	"kg": 0.96,
	"spread": [0.35, 1.5, 4.0, 0.5],
	"recoil": [0.5, 0.15],
	"range": 120,
	"sound": "pistol",
	"art": {"muzzle": 0.179, "muzzle_offset": Vector3(0.0, 0.0533, 0.0), "hands": 2, "measured_grip": true, "mag_node": "magazine", "bolt_node": "slide", "bolt_travel": 0.03, "cycle_style": "slide", "cycle_time": 0.09, "grip_socket": Vector3(-0.012, 0.002, 0.004), "support_grip": Vector3(-0.028, -0.004, -0.004), "hand_grip": {"curl": 70.0, "support_curl": 60.0, "support": "side"}, "forearm_scale": 0.85, "reload": {"style": "pistol"}, "view": {"aim": Vector3(0.0, -0.07, -0.306)}},
}
