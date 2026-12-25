extends RefCounted

## German 9 mm submachine gun: slow, controllable fire.

const ROW := {
	"id": &"ww2_mp40",
	"name": "MP40",
	"category": "primary",
	"base": "smg",
	"fire": "auto",
	"modes": ["auto"],
	"rpm": 500,
	"damage": 18,
	"magazine": 32,
	"reserve": 160,
	"reload": 3.0,
	"kg": 4.0,
	"spread": [0.6, 2.2, 4.8, 0.55],
	"recoil": [0.22, 0.11],
	"range": 90,
	"sound": "smg",
	"art": {"muzzle": 0.583, "muzzle_offset": Vector3(0.0, 0.1216, 0.0), "measured_grip": true, "mag_node": "magazine", "grip_socket": Vector3(0.0, -0.036, 0.01), "support_grip": Vector3(0.0, 0.06, -0.17), "hands_life": 1.0, "reload": {"style": "magazine", "anchors": {"below": [0.0, -0.12, -0.14], "pouch": [-0.07, -0.18, -0.12]}}, "view": {"aim": Vector3(0.0, -0.152, -0.42)}, "bolt_node": "bolt", "bolt_travel": 0.06},
}
