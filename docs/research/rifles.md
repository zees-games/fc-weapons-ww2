<p align="right"><a href="../../README.md">← Back to README</a></p>

# Rifles lane: research

Real figures, the basis for the `ww2_` data. Checked against the English Wikipedia infoboxes on 2026-12-24 (calibre,
feed, velocity, length); cyclic/aimed rates and accessory notes are general reference knowledge, not page-verified.

| id | weapon | cartridge | capacity | action / mode | practical rate | reload | muzzle velocity | length | mass |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `ww2_kar98k` | Karabiner 98k | 7.92x57 Mauser | 5 internal | bolt | ~15 rpm aimed | 5-round stripper clip or single rounds | 760 m/s | 1.110 m | 3.9 kg |
| `ww2_lee_enfield_no4` | Lee-Enfield No.4 Mk I | .303 British | 10 (detachable box, kept in the rifle) | bolt, cock-on-closing | 20-30 rpm | two 5-round chargers | 744 m/s | 1.129 m | 4.1 kg |
| `ww2_mosin_9130` | Mosin-Nagant M91/30 | 7.62x54R | 5 internal | bolt | ~10-15 rpm | 5-round stripper clip; single rounds when scoped (PU sits over the clip guide) | 865 m/s | 1.232 m | 4.0 kg |
| `ww2_arisaka_t99` | Arisaka Type 99 short rifle | 7.7x58 Arisaka | 5 internal | bolt | ~15 rpm | 5-round stripper clip | 730 m/s | 1.118 m | 3.8 kg |
| `ww2_m1_carbine` | M1 Carbine | .30 Carbine | 15 box (30 from 1944) | gas, semi-auto | ~40 rpm aimed | detachable magazine | 607 m/s | 0.904 m | 2.4 kg |
| `ww2_svt40` | Tokarev SVT-40 | 7.62x54R | 10 box | gas, semi-auto | 20-25 rpm aimed | detachable magazine, usually topped up with stripper clips | 830 m/s | 1.226 m | 3.85 kg |
| `ww2_g43` | Gewehr 43 | 7.92x57 Mauser | 10 box | gas, semi-auto | ~30 rpm | detachable magazine or two 5-round clips | 746-776 m/s | 1.115 m | 4.4 kg |
| `ww2_stg44` | Sturmgewehr 44 | 7.92x33 Kurz | 30 box | gas, select fire | 500-600 rpm cyclic | detachable magazine | 685 m/s | 0.940 m | 4.6 kg |
| `ww2_m1897_trench` | Winchester M1897 Trench Gun | 12 gauge (00 buck) | 5 tube + 1 | pump; slam-fires (no disconnector) | ~1 shot/s | shells one at a time | ~370 m/s | 1.000 m | 3.6 kg |

## Historically real attachments

| weapon | scope | muzzle | other |
| --- | --- | --- | --- |
| kar98k | ZF39 (4x); also ZF41 long eye relief | S84/98 III bayonet; Schiessbecher grenade cup | |
| lee_enfield_no4 | No.32 (3.5x), the No.4(T) | No.4 spike bayonet; No.36 cup discharger (mostly No.1) | |
| mosin_9130 | PU (3.5x); PEM (4x) | socket spike bayonet; BraMit suppressor | |
| arisaka_t99 | Type 99 4x (side offset) | Type 30 sword bayonet | wire monopod and anti-aircraft lead arms (part of the rifle) |
| m1_carbine | M3 infrared night sight (M3 Carbine) | M4 bayonet (late 1944) | M8 grenade launcher; 30-round magazine |
| svt40 | PU (3.5x) | SVT knife bayonet | |
| g43 | ZF4 (4x) | none (no bayonet lug) | Schalldaempfer was trial only, left out |
| stg44 | ZF4 (4x); Zielgeraet 1229 night sight (rare, left out) | none fitted as standard | Krummlauf curved barrel (left out: needs its own behaviour) |
| m1897_trench | none | M1917 sword bayonet | |

Iron sights are the default on every rifle: no optic unless fitted.
