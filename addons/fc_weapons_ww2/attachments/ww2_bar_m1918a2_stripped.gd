extends RefCounted

## The bipod taken off, as many gunners did to save its weight.

const ROW := {
	"id": &"ww2_bar_m1918a2_stripped",
	"name": "Bipod removed",
	"description": "The bipod left behind: quicker to bring up and steadier on the move, but its fire spreads wider.",
	"mount": "bipod",
	"weapons": ["ww2_bar_m1918a2"],
	"hides": ["bipod"],
	"scale": {"deploy_ticks": 0.8, "spread_moving": 0.8, "spread": 1.2},
}
