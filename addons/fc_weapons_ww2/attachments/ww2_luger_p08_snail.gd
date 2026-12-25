extends RefCounted

## The TM08 32-round drum, slow to change.

const ROW := {
	"id": &"ww2_luger_p08_snail",
	"name": "Snail drum",
	"description": "The TM08 32-round drum, slow to change.",
	"mount": "magazine",
	"weapons": ["ww2_luger_p08"],
	"hides": ["magazine"],
	"add": {"magazine": 24},
	"scale": {"reload_ticks": 1.45},
}
