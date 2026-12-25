extends RefCounted

## Fifty rounds, slower to change.

const ROW := {
	"id": &"ww2_thompson_m1a1_drum",
	"name": "50-round drum",
	"description": "Fifty rounds, slower to change.",
	"mount": "magazine",
	"weapons": ["ww2_thompson_m1a1"],
	"hides": ["magazine"],
	"add": {"magazine": 20},
	"scale": {"reload_ticks": 1.35},
}
