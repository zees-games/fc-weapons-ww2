extends RefCounted

## Soviet submachine gun: very fast fire from a 71-round drum, or a 35-round stick.

const ROW := {
	"id": &"ww2_ppsh41",
	"name": "PPSh-41",
	"category": "primary",
	"base": "smg",
	"fire": "auto",
	"rpm": 900,
	"damage": 15,
	"magazine": 71,
	"reserve": 142,
	"reload": 4.0,
	"kg": 5.3,
	"spread": [0.8, 2.7, 5.5, 0.65],
	"recoil": [0.24, 0.16],
	"range": 90,
	"mounts": ["magazine"],
	"sound": "smg",
	"art": {"muzzle": 0.553, "muzzle_offset": Vector3(0.0, 0.0687, 0.0), "measured_grip": true, "mag_node": "magazine", "grip_socket": Vector3(0.0, -0.036, 0.01), "support_grip": Vector3(0.0, 0.02, -0.2), "hands_life": 1.0, "reload": {"style": "magazine", "anchors": {"below": [0.0, -0.12, -0.14], "pouch": [-0.07, -0.18, -0.12]}}, "view": {"aim": Vector3(0.0, -0.096, -0.42)}, "bolt_node": "bolt", "bolt_travel": 0.05},
}
