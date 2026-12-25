extends RefCounted

## The spike socket bayonet made for the Sten from 1942.

const ROW := {
	"id": &"ww2_sten_mk2_bayonet",
	"name": "Sten spike bayonet",
	"description": "8-inch spike in the barrel nut: a gun bash reaches further and hits harder.",
	"mount": "bayonet",
	"weapons": ["ww2_sten_mk2"],
	"scale": {"deploy_ticks": 1.05, "spread_moving": 1.05},
	"params": {"bash_damage": 55.0, "bash_reach": 2.1},
}
