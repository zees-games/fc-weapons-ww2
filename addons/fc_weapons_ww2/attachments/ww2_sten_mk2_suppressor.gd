extends RefCounted

## The silenced Sten's barrel casing: quiet, shorter reach.

const ROW := {
	"id": &"ww2_sten_mk2_suppressor",
	"name": "Mk IIS suppressor",
	"description": "The silenced Sten's barrel casing: quiet, shorter reach.",
	"mount": "muzzle",
	"weapons": ["ww2_sten_mk2"],
	"params": {"suppressed": true},
	"blocks": ["bayonet"],
	"scale": {"max_range": 0.85},
}
