extends RefCounted

## The 10-inch M1 bayonet, on the lug under the gas cylinder.
const ROW := {
	"id": &"ww2_m1_garand_bayonet", "name": "M1 Bayonet", "description": "10-inch blade: a rifle bash reaches further and hits harder.",
	"mount": "bayonet", "weapons": ["ww2_m1_garand"], "scale": {"deploy_ticks": 1.05, "spread_moving": 1.05},
	"params": {"bash_damage": 65.0, "bash_reach": 2.3},
}
