extends RefCounted

## US Rifle, Caliber .30, M1. Real: 8-round en-bloc clip, .30-06 at 853 m/s, 4.31 kg, about 45 aimed rounds a minute (cyclic
## far higher), 1.10 m long. Against battle_rifle: hits harder and settles faster, with 8 rounds instead of 20.
const ROW := {
	"id": &"ww2_m1_garand", "name": "M1 Garand", "category": "primary", "base": "battle_rifle",
	"fire": "semi", "rpm": 280, "damage": 44, "magazine": 8, "reserve": 64, "reload": 2.1, "kg": 4.3,
	"spread": [0.2, 2.6, 5.5, 0.35], "bloom": [0.8, 3.6], "recoil": [1.35, 0.25], "range": 220,
	"mounts": ["optic", "bayonet"], "sound": "battle",
	"art": {
		"world_matte": 0.2, "measured_grip": true,
		"mag_node": "magazine", "bolt_node": "bolt", "bolt_travel": 0.085, "cycle_style": "slide", "cycle_time": 0.09,
		"last_shot": {"eject": true, "rounds": "rounds", "hold_open": true, "cue": "last_shot", "velocity": Vector3(0.7, 2.6, 0.4), "spin": Vector3(10.0, 2.0, 5.0)},
		"grip_socket": Vector3(0.0, -0.02, 0.02), "world_support_grip": Vector3(0.0, 0.02, -0.33), "fore_along": 0.6,
		"muzzle": 0.812, "muzzle_offset": Vector3(0.0, 0.0655, 0.0), "eject_port": [0.9, 0.85, 0.5],
		"reload": {"style": "magazine", "anchors": {"well": [0.0, 0.031, -0.15], "below": [-0.02, 0.24, -0.12], "show": [-0.09, 0.17, -0.13], "pouch": [-0.08, -0.2, -0.15]}},
		"view": {"aim": Vector3(0.0, -0.0948, -0.47), "ads_cut": {"node": "body", "z": 0.07, "clip": true, "past": true}}, "ads": {"iron_cut": 0.0},
	},
}
