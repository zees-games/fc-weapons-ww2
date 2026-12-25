extends RefCounted

## British 9 mm submachine gun with its magazine on the left.

const ROW := {
	"id": &"ww2_sten_mk2",
	"name": "Sten Mk II",
	"category": "primary",
	"base": "smg",
	"fire": "auto",
	"modes": ["auto", "semi"],
	"rpm": 550,
	"damage": 17,
	"magazine": 32,
	"reserve": 160,
	"reload": 3.2,
	"kg": 3.2,
	"spread": [0.7, 2.4, 5.0, 0.6],
	"recoil": [0.26, 0.15],
	"range": 70,
	"mounts": ["muzzle", "bayonet"],
	"sound": "smg",
	"art": {"muzzle": 0.495, "muzzle_offset": Vector3(0.0, 0.0519, 0.0), "measured_grip": true, "mag_node": "magazine", "grip_socket": Vector3(0.0, -0.036, 0.01), "support_grip": Vector3(0.0, 0.035, -0.24), "hands_life": 1.0, "reload": {"style": "magazine", "anchors": {"below": [-0.16, -0.03, -0.1], "pouch": [-0.14, -0.18, -0.08]}}, "view": {"aim": Vector3(0.0, -0.079, -0.42)}, "bolt_node": "bolt", "bolt_travel": 0.05},
}
