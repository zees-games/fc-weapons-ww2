extends RefCounted

## US .45 submachine gun: slow, steady fire.

const ROW := {
	"id": &"ww2_m3_greasegun",
	"name": "M3 Grease Gun",
	"category": "primary",
	"base": "smg",
	"fire": "auto",
	"modes": ["auto"],
	"rpm": 450,
	"damage": 22,
	"magazine": 30,
	"reserve": 150,
	"reload": 3.2,
	"kg": 3.7,
	"spread": [0.65, 2.3, 4.9, 0.55],
	"recoil": [0.3, 0.14],
	"range": 70,
	"mounts": ["muzzle"],
	"sound": "smg",
	"art": {"muzzle": 0.613, "muzzle_offset": Vector3(0.0, 0.1129, 0.0), "measured_grip": true, "mag_node": "magazine", "grip_socket": Vector3(0.0, -0.036, 0.01), "support_grip": Vector3(0.0, 0.05, -0.16), "hands_life": 1.0, "reload": {"style": "magazine", "anchors": {"below": [0.0, -0.12, -0.14], "pouch": [-0.07, -0.18, -0.12]}}, "view": {"aim": Vector3(0.0, -0.167, -0.42)}},
}
