extends RefCounted

## Half the drum's rounds, much faster to change.

const ROW := {
	"id": &"ww2_ppsh41_stick",
	"name": "35-round stick",
	"description": "Half the drum's rounds, much faster to change.",
	"mount": "magazine",
	"weapons": ["ww2_ppsh41"],
	"hides": ["magazine"],
	"add": {"magazine": -36},
	"scale": {"reload_ticks": 0.7},
}
