<p align="right"><a href="../../README.md">← Back to README</a></p>

# Support lane: research

Real figures, the basis for the `ww2_` data. Checked against the English Wikipedia articles on 2026-12-24 where an
infobox gives the figure (BAR, Bren, MG 42, DP-27, Panzerschreck, Mk 2, Stielhandgranate 24); reload times, blast radii,
rocket speeds for the bazooka and the melee figures are general reference knowledge, not page-verified.

## Guns

| id | weapon | cartridge | feed | cyclic rate | modes | reload | muzzle velocity | length | mass |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `ww2_bar_m1918a2` | Browning M1918A2 | .30-06 | 20 box | 300-450 slow, 500-650 fast | two auto rates (no semi on the A2) | ~3 s box | 860 m/s | 1.215 m | 8.8 kg |
| `ww2_bren_mk2` | Bren Mk II | .303 British | 30 box (curved, top; 28 usually loaded) | 500-520 | auto, semi | ~3 s; spare barrel swap | 744 m/s | 1.156 m | 10.2 kg |
| `ww2_mg42` | MG 42 | 7.92x57 Mauser | 50-round belt drum or belt (250) | 1200 (900-1500) | auto only | ~5-7 s belt | 740 m/s | 1.220 m | 11.6 kg |
| `ww2_dp27` | Degtyaryov DP-27 | 7.62x54R | 47 pan (top) | 550 | auto only | ~4-5 s pan | 840 m/s | 1.270 m | 9.1 kg (11.5 loaded) |

## Rocket launchers

| id | weapon | rocket | capacity | rocket speed | effective range | reload | length | mass | rocket effect |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `ww2_bazooka_m1` | M1 / M1A1 2.36 in | M6A1 HEAT, 1.5 kg | 1 | ~81 m/s | ~140 m | ~6 s (loader wires the rocket) | 1.37 m | 5.9 kg | HEAT; small anti-personnel radius (~5 m) |
| `ww2_panzerschreck` | RPzB 54, 88 mm | RPzBGr 4322, 3.3 kg | 1 | ~110 m/s | 150 m | ~6-7 s | 1.64 m | 11 kg (with shield) | HEAT; larger than the bazooka, heavy backblast smoke |

## Grenades

| id | weapon | fuse | filling | casualty radius | notes |
| --- | --- | --- | --- | --- | --- |
| `ww2_mk2_grenade` | Mk 2 "pineapple" | 4-5 s from spoon release (can be cooked) | ~52 g TNT | ~5-10 m, fragments further | fragmentation; 595 g |
| `ww2_stielhandgranate` | Stielhandgranate 24 | 4-5 s from the pull cord | ~170 g TNT | ~6-8 m, mostly blast | offensive: more blast, less fragmentation; thrown further (handle) |
| `ww2_molotov` | Molotov cocktail | none; breaks on impact | petrol bottle with a lit rag | pool of fire ~3 m | Winter War / Soviet use; area denial |

## Melee

| id | weapon | notes |
| --- | --- | --- |
| `ww2_trench_knife` | US Mark I trench knife (M1918) | 17 cm double-edged blade, knuckle-duster guard, skull-crusher pommel |
| `ww2_entrenching_spade` | entrenching spade | slower, longer reach and more damage than the knife |

## Historically real attachments

| weapon | attachment | built |
| --- | --- | --- |
| bar_m1918a2 | M1918A2 bipod (removable; troops often took it off) | split node; `ww2_bar_m1918a2_stripped` takes it off [1] |
| bren_mk2 | Mk II bipod; 100-round drum (anti-aircraft) | bipod split; `ww2_bren_mk2_drum100` [2] |
| mg42 | bipod; MG Z.F. optic on the Lafette tripod only | bipod split; no optic (tripod use only) |
| dp27 | bipod (issued fitted) | split if the mesh allows |

[1] <https://warfarehistorynetwork.com/article/the-browning-automatic-rifle/>
[2] <https://forgottenweapons.com/bren-100-round-drum>, <https://en.wikipedia.org/wiki/Bren_light_machine_gun>
| bazooka_m1, panzerschreck | none (the RPzB 54 shield is part of the weapon) | |
| grenades, molotov, knife, spade | none | |

Iron sights are the default on every gun here: none of them took an issue optic off a tripod.
