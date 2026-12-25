extends RefCounted

## The anti-aircraft pan: 100 rounds, heavy to carry and slow to change.

const ROW := {
	"id": &"ww2_bren_mk2_drum100",
	"name": "100-round drum",
	"description": "The anti-aircraft drum: 100 rounds, slow to bring up and slower to change.",
	"mount": "magazine",
	"weapons": ["ww2_bren_mk2"],
	"hides": ["magazine"],
	"add": {"magazine": 72},
	"scale": {"reload_ticks": 1.8, "deploy_ticks": 1.2, "spread_moving": 1.2},
}
