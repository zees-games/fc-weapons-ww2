extends RefCounted

## Written by tools/build_tables.py from the per-weapon files. Never edit it.

const WEAPONS := {
	&"ww2_bar_m1918a2": preload("res://addons/fc_weapons_ww2/weapons/ww2_bar_m1918a2.gd"),
	&"ww2_bazooka_m1": preload("res://addons/fc_weapons_ww2/weapons/ww2_bazooka_m1.gd"),
	&"ww2_bren_mk2": preload("res://addons/fc_weapons_ww2/weapons/ww2_bren_mk2.gd"),
	&"ww2_dp27": preload("res://addons/fc_weapons_ww2/weapons/ww2_dp27.gd"),
	&"ww2_entrenching_spade": preload("res://addons/fc_weapons_ww2/weapons/ww2_entrenching_spade.gd"),
	&"ww2_m1_garand": preload("res://addons/fc_weapons_ww2/weapons/ww2_m1_garand.gd"),
	&"ww2_mg42": preload("res://addons/fc_weapons_ww2/weapons/ww2_mg42.gd"),
	&"ww2_mk2_grenade": preload("res://addons/fc_weapons_ww2/weapons/ww2_mk2_grenade.gd"),
	&"ww2_molotov": preload("res://addons/fc_weapons_ww2/weapons/ww2_molotov.gd"),
	&"ww2_panzerschreck": preload("res://addons/fc_weapons_ww2/weapons/ww2_panzerschreck.gd"),
	&"ww2_stielhandgranate": preload("res://addons/fc_weapons_ww2/weapons/ww2_stielhandgranate.gd"),
	&"ww2_trench_knife": preload("res://addons/fc_weapons_ww2/weapons/ww2_trench_knife.gd"),
}

const ATTACHMENTS := {
	&"ww2_m1_garand_bayonet": preload("res://addons/fc_weapons_ww2/attachments/ww2_m1_garand_bayonet.gd"),
	&"ww2_m1_garand_m84": preload("res://addons/fc_weapons_ww2/attachments/ww2_m1_garand_m84.gd"),
}

const CREDITS := [
	{"id": "ww2_bar_m1918a2", "model": "M1918A2 BAR", "part": "model", "author": "Shorty_Digitan", "licence": "CC-BY-4.0", "url": "https://sketchfab.com/3d-models/f3eda10014fb44d4a6912ee9c742d67a"},
	{"id": "ww2_bazooka_m1", "model": "M1 Bazooka", "part": "model", "author": "felixpoirier", "licence": "CC-BY-4.0", "url": "https://sketchfab.com/3d-models/c998e8a04fe44449aefc9de2ec54e51b"},
	{"id": "ww2_bazooka_m1", "model": "M1 Bazooka side sights", "part": "model", "author": "gamemann", "licence": "MIT", "url": "https://github.com/zees-games/fc-weapons-ww2"},
	{"id": "ww2_bren_mk2", "model": "Bren Mk 2", "part": "model", "author": "Shorty_Digitan", "licence": "CC-BY-4.0", "url": "https://sketchfab.com/3d-models/49cdc2f6f7054083a448fe54b9c07123"},
	{"id": "ww2_dp27", "model": "The Degtyaryov machine gun (DP-27/DP-28)", "part": "model", "author": "TheDevilsEye", "licence": "CC-BY-4.0", "url": "https://sketchfab.com/3d-models/a5a4721195964569bba28925769b2569"},
	{"id": "ww2_entrenching_spade", "model": "Entrenching Spade", "part": "model", "author": "caboose3d", "licence": "CC-BY-4.0", "url": "https://sketchfab.com/3d-models/dd42667505104df8b3de54ecbbac08ec"},
	{"id": "ww2_m1_garand", "model": "M1 Garand ( US Rifle, Caliber .30, M1)", "part": "model", "author": "Sky_Hunter", "licence": "CC-BY-4.0", "url": "https://sketchfab.com/3d-models/m1-garand-us-rifle-caliber-30-m1-1be4bb0f8c05423abdccb50b779de6e6"},
	{"id": "ww2_m1_garand", "model": "The Free Firearm Sound Library", "part": "sound", "author": "Ben Jaszczak, Brian Nelson, Kevin Heras, Matthew Nanney (freefirearmsfx.com)", "licence": "CC0-1.0", "url": "https://opengameart.org/content/the-free-firearm-sound-library"},
	{"id": "ww2_m1_garand_bayonet", "model": "Own work (tools/models/ww2_m1_garand.py)", "part": "model", "author": "gamemann", "licence": "MIT", "url": "https://github.com/zees-games/fc-weapons-ww2"},
	{"id": "ww2_m1_garand_m84", "model": "Own work (tools/models/ww2_m1_garand.py)", "part": "model", "author": "gamemann", "licence": "MIT", "url": "https://github.com/zees-games/fc-weapons-ww2"},
	{"id": "ww2_mg42", "model": "MASCHINENGEWEHR (MG 42)", "part": "model", "author": "drcrazzie", "licence": "CC-BY-4.0", "url": "https://sketchfab.com/3d-models/a7c6b122b8654160a72e19a783fb6b9d"},
	{"id": "ww2_mg42", "model": "MG 42 belt drum", "part": "model", "author": "gamemann", "licence": "MIT", "url": "https://github.com/zees-games/fc-weapons-ww2"},
	{"id": "ww2_mk2_grenade", "model": "MK2 Grenade", "part": "model", "author": "stefan.lengyel1", "licence": "CC-BY-4.0", "url": "https://sketchfab.com/3d-models/9e0d986eeea849c78bcfae3474d85fa0"},
	{"id": "ww2_molotov", "model": "Molotov", "part": "model", "author": "thisisruslan", "licence": "CC-BY-4.0", "url": "https://sketchfab.com/3d-models/d78c0bfaf7e2448cbd98a485ab079ad2"},
	{"id": "ww2_panzerschreck", "model": "Panzerschreck", "part": "model", "author": "Tactical_Beard", "licence": "CC-BY-4.0", "url": "https://sketchfab.com/3d-models/33546ba8dab24ae695966602092b9b44"},
	{"id": "ww2_stielhandgranate", "model": "Stielhandgranate", "part": "model", "author": "den4ik4irik", "licence": "CC-BY-4.0", "url": "https://sketchfab.com/3d-models/2408cf6f9ce7495e9ec7aea83774e8c2"},
	{"id": "ww2_trench_knife", "model": "Trench Knife", "part": "model", "author": "dakotakimble", "licence": "CC-BY-4.0", "url": "https://sketchfab.com/3d-models/aafbf9c185a346989cdfffd8fc58701d"},
]
