extends RefCounted

## .303, top magazine loaded with 28, sights offset left of it.

const ROW := {
	"id": &"ww2_bren_mk2",
	"name": "Bren Mk 2",
	"category": "primary",
	"base": "lmg",
	"modes": ["auto", "semi"],
	"rpm": 510,
	"damage": 30,
	"magazine": 28,
	"reserve": 140,
	"reload": 3.0,
	"kg": 10.2,
	"spread": [0.45, 3.4, 6.0, 0.3],
	"recoil": [0.35, 0.15],
	"range": 230,
	"mounts": ["magazine"],
	"sound": "lmg",
	"art": {
		"view_tints": {"Bren_Main": Color(0.55, 0.55, 0.57), "Bren_rear_sight": Color(0.55, 0.55, 0.57), "Bren_Magazine": Color(0.55, 0.55, 0.57)},
		"muzzle": 0.8,
		"muzzle_offset": Vector3(0, 0.07, 0),
		"support_grip": Vector3(0, -0.01, -0.25),
		"mag_node": "magazine",
		"bolt_node": "bolt",
		"bolt_travel": 0.07,
		"reload": {"style": "magazine", "anchors": {"below": [0, 0.32, -0.14]}},
		"view": {"scale": 0.55, "aim": Vector3(0.025, -0.117, -0.373)},
	},
}
