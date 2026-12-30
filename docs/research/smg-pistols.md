<p align="right"><a href="../../README.md">← Back to README</a></p>

# SMGs and pistols: research basis

Real figures for the nine weapons of the SMG and pistol lane. The pack's numbers are balanced against
fc-weapons' defaults; these are what they start from. Reload times are estimates of a practised soldier's
magazine change, not a measured standard.

| Weapon | Cartridge | Magazine | Action | Cyclic rate | Reload (est.) | Length / barrel | Historical attachments |
|---|---|---|---|---|---|---|---|
| `ww2_m1911a1` | .45 ACP | 7 (+1) | semi | - | 2.0 s | 216 / 127 mm | none standard |
| `ww2_luger_p08` | 9x19 mm | 8 | semi | - | 2.3 s | 222 / 100 mm | TM08 32-round snail drum (issued with the long LP08, fits the P08) |
| `ww2_walther_p38` | 9x19 mm | 8 | semi (DA/SA) | - | 2.1 s | 216 / 125 mm | none standard |
| `ww2_tt33` | 7.62x25 mm | 8 | semi | - | 2.0 s | 196 / 116 mm | none standard |
| `ww2_thompson_m1a1` | .45 ACP | 20 or 30 | select fire | ~700 rpm | 3.0 s | 813 / 267 mm | 30-round box |
| `ww2_mp40` | 9x19 mm | 32 | full auto only | ~500 rpm | 3.0 s | 833 (630 folded) / 251 mm | none standard |
| `ww2_ppsh41` | 7.62x25 mm | 71 drum or 35 stick | select fire | ~900 rpm | drum 4.0 s, stick 2.8 s | 843 / 269 mm | 35-round curved stick (1942 on) |
| `ww2_sten_mk2` | 9x19 mm | 32 | select fire | ~550 rpm | 3.2 s (side feed) | 762 / 197 mm | Mk IIS integral suppressor |
| `ww2_m3_greasegun` | .45 ACP | 30 | full auto only | ~450 rpm | 3.2 s | 757 (579 retracted) / 203 mm | OSS suppressed barrel (Bell Laboratories / High Standard, 1944) |

## Notes

- **Thompson magazines.** The M1 and M1A1 dropped the receiver cuts for the drum: they take 20 and 30-round
  box magazines only (the 50-round L drum is an M1928A1 and earlier part). The gun carries the 20-round box
  its model shows; the 30-round box is the attachment.
- **Sten Mk IIS.** The suppressor is built round its own ported barrel. It replaces the Mk II barrel and
  barrel nut. It was fired in semi-automatic except in emergencies.
- **M3 suppressor.** About 1,000 barrels made for the OSS. It screws on in place of the standard barrel.
- **MP40.** No issued suppressor or optic. The stock folds under the receiver.
- **Sten bayonet.** The Mk I socket spike (1942, 203 mm blade) fits inside the Mk II barrel nut; not with the
  Mk IIS casing. <https://en.wikipedia.org/wiki/Sten_bayonet_mk_I>, <https://www.iwm.org.uk/collections/item/object/30002606>
- **Left out on purpose:** M1911A1, P38 and TT-33 suppressors (experimental or post-war), Luger suppressors
  (trials only), and any pistol or SMG optic.

## Sources

- Thompson drum fit: <https://www.americanrifleman.org/content/war-drums-the-thompson-drum-magazine-in-combat/>,
  <https://www.auto-ordnance.com/thompson-m1/>
- M3 suppressor: <https://www.forgottenweapons.com/suppressed-oss-m3-grease-gun-and-bushmaster-booby-trap-trigger/>,
  <https://smallarmsreview.com/?p=33836>
- The remaining figures are the standard published specifications (the Wikipedia article for each weapon);
  they were not re-checked page by page.
