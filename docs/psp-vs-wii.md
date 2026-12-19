# Shiren 3: what the PSP version changed compared with the Wii version

Compared: the JP PSP release (ULJS00239, original Japanese files) against the US Wii release (RFSEEB).
I unpacked the Wii data archive (`body.dat`) and compared the game tables line by line.
The Japanese Wii release may differ a little from the US one; I compared against the US Wii disc because that is the version you would port to.

Tags:
- **[files]** I checked it in the game files myself.
- **[web]** It comes only from Japanese wikis or the official site, and I couldn't confirm it in the files.
- **Data**: a table or text change. It can be copied to the Wii by editing data files.
- **Code**: needs PowerPC code written for the Wii executable.

---

## 1. New content

### Six PSP-only solo dungeons. Data, plus probably some code [files + web]
| Internal | Name | Who | Items |
|---|---|---|---|
| EXPSP1 | ここはシレン (This is Shiren) | Shiren | identified |
| EXPSP2 | ここでもシレン (Shiren here too) | Shiren | unidentified |
| EXPSP3 | そこはアスカ (That's Asuka) | Asuka | identified |
| EXPSP4 | そこでもアスカ (Asuka there too) | Asuka | unidentified |
| EXPSP5 | むこうはセンセー (Over there, Sensei) | Sensei | identified |
| EXPSP6 | むこうでもセンセー (Sensei over there too) | Sensei | unidentified |

- 30 floors each, solo, no items brought in, level resets [web: atwiki]. They unlock together with the "Anywhere Dungeon" [web].
- In the files [files]: `dungeon.ini` rows d048 and d050–d054, plus their monster, item, music and water tables (xt113–142, st098+, wt rows). `barara_48` and `barara_50`–`54` hold the floor tables; on the PSP they are 5–6 times larger, while the Wii copies are empty placeholders. `script_map.ini` points them at `rd_other.fsb`, and `text.ini` has the six place names.
- On the PSP, slot d048 is the one the Wii uses for the **Versus Cave (対戦の洞窟)**. The PSP dropped that dungeon to make room.
- **How portable:** most of the dungeon is plain data, so it can be copied across. The risky part is the menu that lists the dungeons and the rule that only one character goes in. If the Wii menu code reads the list from `dungeon.ini`, this is a pure data port. If the list is built into the executable, a small code patch is needed. I'd test this first, because it is the biggest feature on the list.

### Not new on the PSP, despite the official site [files]
The Spike page advertises Easy Mode, level carry-over, the Wanderer/Rescue rankings and companion-only gear. All of them are **already in the US Wii data**: `menuname.ini` has `Difficulty.Easy`, the Easy Mode explanation and `Ranking.*`, and the item table has the same companion equipment types. Nothing to port.

---

## 2. Balance changes (all Data)

### Bosses got much more HP [files]
| Boss | Wii HP | PSP HP |
|---|---|---|
| コトダマ / コダマ (Kotodama / Kodama) | 450 / 450 | 500 / 500 |
| コトダマコダマ合体 (combined) | 900 | 1000 |
| からくり姫 (Karakuri Princess) | 500 | 1000 |
| 魔狼太 (Marota) | 400 | 750 |
| 竹取の翁 (Bamboo Cutter) | 300 | 600 |
| イカヅチカミ (Ikazuchikami) | 500 | 700 |
| 魔神イカヅチカミ (Demon Ikazuchikami) | 500 | 1100 |
| イザナミ / イザナミ 2nd form | 200 / 700 | 350 / 1800 |
| 黄泉返り Curas / Kokurai Sennyo / Mashoku-mushi | 300 each | 500 each |
| そぼろ (Soboro) | 250 | 550 |
| KO戦車センシャ (KO Tank) | 300 | 600 |
| ブニョブニョン | 200 | 400 |
| Tsuzura Labyrinth bosses: 天狗番長, Wind Dragon, ヌエ, 甲虫キング, 青炎車, 緑大虎, 白髪鬼, 後鬼/前鬼, 天/地 | 300–1000 | 500–1200 (each about +100 to +500) |

The atwiki user reports of stronger Tsuzura and story bosses match this.

### Other balance changes [files]
| Change | Wii | PSP | File |
|---|---|---|---|
| Gitan Mamel Gitan drop | 2000 | 500 | param.ini |
| Gitan Mamel drop rate | 100% | 20% | monster.ini (mon004) |
| Ultra Gaze Gitan drop | 5000 | 2000 | param.ini |
| Shopkeeper HP | 100 | 120 | monster.ini |
| Yomotsu Hirasaka wind (turns before the wind blows) | 800 | 400 | dungeon.ini d029 |
| Moon Stone appearance weight | 4 (and 3) | 10 (and 7) | item.ini, so Moon Stones turn up more often |
| Power Up / Defense Up duration | 5, 5 turns | 7, 12 turns | param.ini |

### Floor and monster tables [files, not decoded yet]
About 40 of the 64 per-dungeon floor tables (`barara_*.bin`) and all 8 `ms_*.bin` tables differ in size or content. These probably hold the monster, item and trap spawn lists. They are the same format on both systems (only the byte order differs), so they are portable data. I haven't decoded the format yet, so I can't say what changed in each dungeon.

### Things the wikis claim that the files contradict [files]
- Jar of Change always holding 3: the item table is identical on both systems. The atwiki editors had already doubted this one.
- Jar max capacity 7 vs 8: it is 7 on both.
- Item stats, the level/EXP table (`hero.ini`), boss behaviour settings (`monster_boss.ini`) and the item list are otherwise **identical**. No new items were added.

---

## 3. System and presentation changes

| Change | Source | Type | Worth porting? |
|---|---|---|---|
| Dual-wield attack animation is faster | web (atwiki, MDFW) | Code or animation data | Yes, nice to have. Needs investigation |
| More effect messages when a staff or card does nothing (e.g. "the staff missed") | web (atwiki) | Code + text | Yes. Needs the Wii executable changed |
| "Some bug fixes" (unspecified) | web (atwiki) | Code | Unknown which ones |
| Dragon Vein Shrine (地脈のほこら) can no longer record floor info | web (atwiki) | Code | No, it is a removal |
| Local ad-hoc + PSN rescue, Online-ID friend list, rescue ranking | files (`menuname.ini` Friend.*, Rescue.*) + web | Code (networking) | No. Wii servers are dead |
| Versus mode and the Sending/Receiving Jar online features removed | files (`menuname.ini` Pot.*, Top.Competition gone) | Removal | No |
| Data install option, lower-res graphics, PSP textures (.gim), status-icon timing tweaks in `manpu.ini`, bracelet seal icon index shuffle in `item.ini` | files + web | PSP-specific | No |

---

## Short version

**Easy to port (data):** the boss HP buffs, the Gitan Mamel / Ultra Gaze nerfs, the shopkeeper HP, the faster Yomotsu wind, the Moon Stone rate, the longer Power/Defense Up, the price tweaks and the floor tables (once decoded).
**Mostly data, may need a small code patch:** the six solo dungeons.
**Real code work:** faster dual-wield animation, extra staff/card messages, unspecified bug fixes.
**Not worth porting:** networking, removals and PSP-only presentation.

## Sources
- [atwiki: PSP版の変更点](https://w.atwiki.jp/siren3/pages/57.html)
- [Mystery Dungeon Wiki: Shiren 3 PSP differences](https://mysterydungeonwiki.com/wiki/Shiren_3_PSP:Differences_from_the_Wii_release)
- [Spike Chunsoft official page](https://www.spike-chunsoft.co.jp/pages/games/shiren3/psp/)
- [Dengeki Online announcement](https://dengekionline.com/elem/000/000/210/210345/)

## Tools
- `work\tools\wiiat3p.py` unpacks the Wii `body.dat` / `direntry.dat` archive. Each file is a chain of "AT3P" chunks of up to 32000 bytes, compressed with a Chunsoft PX-style scheme. Usage: `python wiiat3p.py <wii DATA\files> <outdir> 0 <suffixes...>`.
- The extracted Wii tables are in `work\wii_x\`. They are read-only copies; no game files were changed.
