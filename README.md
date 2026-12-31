An optional weapons pack for [Fatal Contact](https://github.com/zees-games/game-fatal-contact) with weapons from World War 2.

Requires Godot 4.7+.

## Quality and ongoing improvement

Models, textures, animations and sounds are improved by AI agents from a board of items in [Nightly](https://github.com/gamemann/nightly); improvements ship as new pack versions.

| Part | State |
| --- | --- |
| Pack | In progress; bolt-action and self-loading rifles beyond the M1 Garand are still being added |
| Models | Free CC-BY 4.0 works from Sketchfab, scaled and split for animation; detail and texture quality vary between authors |
| Sounds | Every gun fires its own repitched recordings and launchers add a rocket launch; melee and thrown use generated swings and throws; suppressed shots, blasts and hits are the game's |
| Insignia | No Nazi insignia on any model or texture |

## Use it

Off by default in Fatal Contact.

| | |
| --- | --- |
| Solo | Subscribe to the pack in the Workshop |
| Server, or a local build with the addon linked | `weapons: {packs: [fc_weapons_ww2]}` in the game's `cfg/server/addon/game_fatal_contact_weapons/weapons.yml` |

## Weapons

Side views are rendered from the shipped models (`bash tools/render_shots.sh`), not captured in game. Full list of models and sounds, with licences and the changes made to each: [CREDITS.md](CREDITS.md).

<!-- weapons -->
21 weapons, 10 attachments.

| | Weapon | Kind | Rounds | Attachments | Model by |
| --- | --- | --- | --- | --- | --- |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_entrenching_spade.jpg" width="240" alt="Entrenching Spade"> | Entrenching Spade | melee | - | - | [caboose3d](https://sketchfab.com/3d-models/dd42667505104df8b3de54ecbbac08ec) (CC-BY-4.0) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_trench_knife.jpg" width="240" alt="Mark I Trench Knife"> | Mark I Trench Knife | melee | - | - | [dakotakimble](https://sketchfab.com/3d-models/aafbf9c185a346989cdfffd8fc58701d) (CC-BY-4.0) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_luger_p08.jpg" width="240" alt="Luger P08"> | Luger P08 | sidearm | 8 | Snail drum | [ARIA](https://sketchfab.com/3d-models/p08-luger-stsndard-a6911ae4e07947f492e177396aae7979) (CC-BY-4.0) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_m1911a1.jpg" width="240" alt="M1911A1"> | M1911A1 | sidearm | 7 | - | [Edouard Hamon](https://sketchfab.com/3d-models/colt-m1911a1-cca5663136694ff9ac24e6f8f01911e7) (CC-BY-4.0) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_tt33.jpg" width="240" alt="TT-33"> | TT-33 | sidearm | 8 | - | [e.belous](https://sketchfab.com/3d-models/tulsky-tokarevtt-525134dace5646f282b7ce727e787fe2) (CC-BY-4.0) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_walther_p38.jpg" width="240" alt="Walther P38"> | Walther P38 | sidearm | 8 | - | [David Falke](https://sketchfab.com/3d-models/walther-p38-gameasset-025da25199704b5ebd8b0abf378deee9) (CC-BY-4.0) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_bren_mk2.jpg" width="240" alt="Bren Mk 2"> | Bren Mk 2 | primary | 28 | 100-round drum | [Shorty_Digitan](https://sketchfab.com/3d-models/49cdc2f6f7054083a448fe54b9c07123) (CC-BY-4.0) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_dp27.jpg" width="240" alt="DP-27"> | DP-27 | primary | 47 | - | [TheDevilsEye](https://sketchfab.com/3d-models/a5a4721195964569bba28925769b2569) (CC-BY-4.0) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_m1_garand.jpg" width="240" alt="M1 Garand"> | M1 Garand | primary | 8 | M1 Bayonet, M84 Scope | [Sky_Hunter](https://sketchfab.com/3d-models/m1-garand-us-rifle-caliber-30-m1-1be4bb0f8c05423abdccb50b779de6e6) (CC-BY-4.0) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_bar_m1918a2.jpg" width="240" alt="M1918A2 BAR"> | M1918A2 BAR | primary | 20 | Bipod removed | [Shorty_Digitan](https://sketchfab.com/3d-models/f3eda10014fb44d4a6912ee9c742d67a) (CC-BY-4.0) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_m3_greasegun.jpg" width="240" alt="M3 Grease Gun"> | M3 Grease Gun | primary | 30 | M3 suppressor | [XxRxX](https://sketchfab.com/3d-models/3-grease-gun-3d30b825985647ef80662b84a498449c) (CC-BY-4.0) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_mg42.jpg" width="240" alt="MG 42"> | MG 42 | primary | 50 | - | [drcrazzie](https://sketchfab.com/3d-models/a7c6b122b8654160a72e19a783fb6b9d) (CC-BY-4.0), [gamemann](https://github.com/zees-games/fc-weapons-ww2) (MIT) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_mp40.jpg" width="240" alt="MP40"> | MP40 | primary | 32 | - | [Moony_State](https://sketchfab.com/3d-models/mp-40-ww2-submachine-gun-7ec7e1f9656e4319b8edae0d785699ad) (CC-BY-4.0) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_ppsh41.jpg" width="240" alt="PPSh-41"> | PPSh-41 | primary | 71 | 35-round stick | [Artem Goyko](https://sketchfab.com/3d-models/ppsh-41-089bdfb09ada407da3e75cfcbe2180fe) (CC-BY-4.0) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_sten_mk2.jpg" width="240" alt="Sten Mk II"> | Sten Mk II | primary | 32 | Mk IIS suppressor, Sten spike bayonet | [Arturooo3D](https://sketchfab.com/3d-models/sten-submachine-mk-ii-dc8d51dac7dc4581a004593e4db730ed) (CC-BY-4.0) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_thompson_m1a1.jpg" width="240" alt="Thompson M1A1"> | Thompson M1A1 | primary | 20 | 30-round box | [MaX3Dd](https://sketchfab.com/3d-models/m1a1-thompson-bbeb0c969a084525940c27bbaccb666c) (CC-BY-4.0) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_bazooka_m1.jpg" width="240" alt="M1 Bazooka"> | M1 Bazooka | heavy | - | - | [felixpoirier](https://sketchfab.com/3d-models/c998e8a04fe44449aefc9de2ec54e51b) (CC-BY-4.0), [gamemann](https://github.com/zees-games/fc-weapons-ww2) (MIT) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_panzerschreck.jpg" width="240" alt="Panzerschreck"> | Panzerschreck | heavy | - | - | [Tactical_Beard](https://sketchfab.com/3d-models/33546ba8dab24ae695966602092b9b44) (CC-BY-4.0) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_mk2_grenade.jpg" width="240" alt="Mk 2 Grenade"> | Mk 2 Grenade | thrown | - | - | [stefan.lengyel1](https://sketchfab.com/3d-models/9e0d986eeea849c78bcfae3474d85fa0) (CC-BY-4.0) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_molotov.jpg" width="240" alt="Molotov Cocktail"> | Molotov Cocktail | thrown | - | - | [thisisruslan](https://sketchfab.com/3d-models/d78c0bfaf7e2448cbd98a485ab079ad2) (CC-BY-4.0) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_stielhandgranate.jpg" width="240" alt="Stielhandgranate 24"> | Stielhandgranate 24 | thrown | - | - | [den4ik4irik](https://sketchfab.com/3d-models/2408cf6f9ce7495e9ec7aea83774e8c2) (CC-BY-4.0) |

### Attachments

| | Attachment | Mount | Fits | Model by |
| --- | --- | --- | --- | --- |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_bren_mk2_drum100.jpg" width="240" alt="100-round drum"> | 100-round drum | magazine | Bren Mk 2 | [gamemann](https://github.com/zees-games/fc-weapons-ww2) (MIT) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_thompson_m1a1_box30.jpg" width="240" alt="30-round box"> | 30-round box | magazine | Thompson M1A1 | [gamemann](https://github.com/zees-games/fc-weapons-ww2) (MIT) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_ppsh41_stick.jpg" width="240" alt="35-round stick"> | 35-round stick | magazine | PPSh-41 | [gamemann](https://github.com/zees-games/fc-weapons-ww2) (MIT) |
| removes a part | Bipod removed | bipod | M1918A2 BAR | [gamemann](https://github.com/zees-games/fc-weapons-ww2) (MIT) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_m1_garand_bayonet.jpg" width="240" alt="M1 Bayonet"> | M1 Bayonet | bayonet | M1 Garand | [gamemann](https://github.com/zees-games/fc-weapons-ww2) (MIT) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_m3_greasegun_suppressor.jpg" width="240" alt="M3 suppressor"> | M3 suppressor | muzzle | M3 Grease Gun | [gamemann](https://github.com/zees-games/fc-weapons-ww2) (MIT) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_m1_garand_m84.jpg" width="240" alt="M84 Scope"> | M84 Scope | optic | M1 Garand | [gamemann](https://github.com/zees-games/fc-weapons-ww2) (MIT) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_sten_mk2_suppressor.jpg" width="240" alt="Mk IIS suppressor"> | Mk IIS suppressor | muzzle | Sten Mk II | [gamemann](https://github.com/zees-games/fc-weapons-ww2) (MIT) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_luger_p08_snail.jpg" width="240" alt="Snail drum"> | Snail drum | magazine | Luger P08 | [gamemann](https://github.com/zees-games/fc-weapons-ww2) (MIT) |
| <img src="https://raw.githubusercontent.com/zees-games/fc-weapons-ww2/main/docs/shots/ww2_sten_mk2_bayonet.jpg" width="240" alt="Sten spike bayonet"> | Sten spike bayonet | bayonet | Sten Mk II | [gamemann](https://github.com/zees-games/fc-weapons-ww2) (MIT) |
<!-- /weapons -->

## Work on it

| | |
| --- | --- |
| Add a weapon | [docs/adding-a-weapon.md](docs/adding-a-weapon.md) |
| Link the addons it needs | `tools/link_addons.sh` |
| Rebuild the shared tables and the weapon list | `python3 tools/build_tables.py` |
| Redraw the shots | `bash tools/render_shots.sh` (see [tools/render_shots.gd](tools/render_shots.gd)) |
| Push gate, once per clone | `install -m 755 tools/pre-push.sh "$(git rev-parse --git-common-dir)/hooks/pre-push"` |
| Publish the Workshop pack | `bash tools/publish.sh VERSION --dry-run` |

## Documentation

- [`docs/adding-a-weapon.md`](docs/adding-a-weapon.md): A weapon is a handful of files named after its id.
- [`docs/research/rifles.md`](docs/research/rifles.md): Real figures, the basis for the ww2_ data.
- [`docs/research/smg-pistols.md`](docs/research/smg-pistols.md): Real figures for the nine weapons of the SMG and pistol lane.
- [`docs/research/support.md`](docs/research/support.md): Real figures, the basis for the ww2_ data.

