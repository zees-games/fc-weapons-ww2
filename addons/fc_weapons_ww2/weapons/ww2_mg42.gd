extends RefCounted

## 7.92 mm, the 50-round belt drum, 1200 rounds a minute.

const ROW := {
	"id": &"ww2_mg42",
	"name": "MG 42",
	"category": "primary",
	"base": "lmg",
	"modes": ["auto"],
	"rpm": 1200,
	"damage": 24,
	"magazine": 50,
	"reserve": 250,
	"reload": 6.0,
	"kg": 11.6,
	"spread": [1.2, 4.5, 7.0, 0.7],
	"recoil": [0.4, 0.3],
	"range": 220,
	"sound": "lmg",
	"art": {
		"muzzle": 0.84,
		"muzzle_offset": Vector3(0, 0.038, 0),
		"support_grip": Vector3(0, 0, -0.25),
		"mag_node": "magazine",
		"reload": {"style": "magazine", "rock": 12.0},
		"view": {"scale": 0.55, "aim": Vector3(0.014, -0.11, -0.081)},
	},
}
