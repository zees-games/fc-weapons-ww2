extends RefCounted
## Thirty rounds, a touch slower to change.
const ROW := {
	"id": &"ww2_thompson_m1a1_box30",
	"name": "30-round box",
	"description": "Thirty rounds, a touch slower to change.",
	"mount": "magazine",
	"weapons": ["ww2_thompson_m1a1"],
	"hides": ["magazine"],
	"add": {"magazine": 10},
	"scale": {"reload_ticks": 1.1},
}
