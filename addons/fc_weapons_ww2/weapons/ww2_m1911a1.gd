extends RefCounted

## US Colt .45 service pistol: seven rounds, heavy hit.

const ROW := {
	"id": &"ww2_m1911a1",
	"name": "M1911A1",
	"category": "sidearm",
	"base": "pistol",
	"fire": "semi",
	"rpm": 360,
	"damage": 30,
	"magazine": 7,
	"reserve": 49,
	"reload": 2.0,
	"kg": 1.1,
	"spread": [0.35, 1.6, 4.2, 0.5],
	"recoil": [0.85, 0.22],
	"range": 110,
	"sound": "pistol",
	"art": {"muzzle": 0.179, "muzzle_offset": Vector3(0.0, 0.0651, 0.0), "hands": 2, "measured_grip": true, "mag_node": "magazine", "bolt_node": "slide", "bolt_travel": 0.032, "cycle_style": "slide", "cycle_time": 0.09, "grip_socket": Vector3(-0.012, 0.002, 0.004), "support_grip": Vector3(-0.028, -0.004, -0.004), "hand_grip": {"curl": 70.0, "support_curl": 60.0, "support": "side"}, "forearm_scale": 0.85, "reload": {"style": "pistol"}, "view": {"aim": Vector3(0.0, -0.086, -0.306)}},
}
