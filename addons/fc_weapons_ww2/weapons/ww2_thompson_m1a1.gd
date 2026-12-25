extends RefCounted

## US .45 submachine gun: heavy, a 20-round box, or a 30-round one.

const ROW := {
	"id": &"ww2_thompson_m1a1",
	"name": "Thompson M1A1",
	"category": "primary",
	"base": "smg",
	"fire": "auto",
	"modes": ["auto", "semi"],
	"rpm": 700,
	"damage": 21,
	"magazine": 20,
	"reserve": 150,
	"reload": 3.0,
	"kg": 4.8,
	"spread": [0.7, 2.5, 5.2, 0.6],
	"recoil": [0.3, 0.16],
	"range": 75,
	"mounts": ["magazine"],
	"sound": "smg",
	"art": {"muzzle": 0.463, "muzzle_offset": Vector3(0.0, 0.1007, 0.0), "measured_grip": true, "mag_node": "magazine", "grip_socket": Vector3(0.0, -0.036, 0.01), "support_grip": Vector3(0.0, 0.055, -0.25), "hands_life": 1.0, "reload": {"style": "magazine", "anchors": {"below": [0.0, -0.12, -0.14], "pouch": [-0.07, -0.18, -0.12]}}, "view": {"aim": Vector3(0.0, -0.124, -0.42)}, "bolt_node": "bolt", "bolt_travel": 0.06},
}
