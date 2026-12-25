extends RefCounted

## .30-06, 20-round box, the A2's fast rate (its slow rate is not selectable).

const ROW := {
	"id": &"ww2_bar_m1918a2",
	"name": "M1918A2 BAR",
	"category": "primary",
	"base": "lmg",
	"modes": ["auto"],
	"rpm": 550,
	"damage": 30,
	"magazine": 20,
	"reserve": 120,
	"reload": 3.0,
	"kg": 8.8,
	"spread": [0.6, 3.4, 6.0, 0.35],
	"recoil": [0.45, 0.2],
	"range": 220,
	"mounts": ["bipod"],
	"sound": "lmg",
	"art": {
		"view_tints": {"bipod": Color(0.55, 0.55, 0.57), "body-metal": Color(0.55, 0.55, 0.57), "body-metal-stock": Color(0.55, 0.55, 0.57), "sight": Color(0.55, 0.55, 0.57), "Grip-metal": Color(0.55, 0.55, 0.57), "Reciever": Color(0.55, 0.55, 0.57), "Material": Color(0.55, 0.55, 0.57), "Magazine": Color(0.55, 0.55, 0.57), "Trigger": Color(0.55, 0.55, 0.57)},
		"muzzle": 0.92,
		"muzzle_offset": Vector3(0, 0.07, 0),
		"support_grip": Vector3(0, 0, -0.35),
		"mag_node": "magazine",
		"bolt_node": "bolt",
		"bolt_travel": 0.07,
		"reload": {"style": "magazine", "rock": 12.0},
		"view": {"scale": 0.55, "aim": Vector3(-0, -0.108, -0.265)},
	},
}
