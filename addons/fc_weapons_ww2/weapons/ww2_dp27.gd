extends RefCounted

## 7.62x54R, 47-round pan.

const ROW := {
	"id": &"ww2_dp27",
	"name": "DP-27",
	"category": "primary",
	"base": "lmg",
	"modes": ["auto"],
	"rpm": 550,
	"damage": 28,
	"magazine": 47,
	"reserve": 188,
	"reload": 4.5,
	"kg": 9.1,
	"spread": [0.7, 3.6, 6.2, 0.4],
	"recoil": [0.35, 0.2],
	"range": 220,
	"sound": "lmg",
	"art": {
		"muzzle": 0.97,
		"muzzle_offset": Vector3(0, 0.048, 0),
		"support_grip": Vector3(0, 0.02, -0.3),
		"mag_node": "magazine",
		"reload": {"style": "magazine", "anchors": {"below": [0, 0.26, -0.3]}},
		"view": {"scale": 0.55, "aim": Vector3(-0, -0.103, -0.255)},
	},
}
