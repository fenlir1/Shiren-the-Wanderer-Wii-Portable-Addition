# How the patch works

Addresses are Wii `main.dol` virtual addresses (RFSE) unless marked PSP (EBOOT virtual address).

## Pipeline

```
input/jp.iso       --isoget/cpkx--> work/jp_x/{barara/, *.ini}         (PSP data)
input/wii_disc/    --body.dat-----> work/wii_x/, work/expsp/          (the Wii files we change)

make.py mod     wiiport.py      PSP balance rows -> monster/param/item.ini, dungeon_base.ini
                expsp_ini.py    + the six PSP-only dungeons' rows -> dungeon.ini
                expsp_data.py   + place names (text.ini), map script entries (script_map.ini, rd_other.fsb)
                TEXT_EDITS      "Pick-up Animation" -> "Fast Mode" (text.ini)
                barara.py       PSP floor tables -> big-endian Wii format
                mkbanner_wiifont.py + bannertex.py  six new floor banners (banner_100..105.tex)
                => work/wii_mod/ (45 files)

make.py riivolution   wiibuild.py   recompress each file and place it in its own body.dat slot,
                                    new banners in free space, new direntry.dat, code as <memory> patches
make.py iso           wiiapply.py   copy of the disc + dolpatch.py (main.dol) + the same body.dat writes
                      wit copy      -> ISO, then the disc's region block is restored at 0x4E000
```

## The Wii data archive

`DATA/files/body.dat` holds every game file; `direntry.dat` lists them (32-byte rows: a
28-byte name and a big-endian offset, sorted by name, with the row count first). Each file is
stored compressed in "AT3P" chunks of up to 32,000 bytes ([tools/wiiat3p.py](../tools/wiiat3p.py)
reads and writes them). The space a file may use runs up to the next file's offset.

[tools/wiibuild.py](../tools/wiibuild.py) recompresses each changed file and checks that it fits
its original slot, so files are patched in place and nothing moves. The six new banners have no
slot of their own: each goes into the unused tail of banner 92-97's slot, and `direntry.dat` gets
six new rows. Riivolution then replaces those byte ranges of `body.dat` and the whole `direntry.dat`
at load time.

## PSP data ported to the Wii

- **Balance** ([tools/wiiport.py](../tools/wiiport.py)): whole rows copied from the PSP ini files
  for the bosses, a few monsters and items, two shop prices, two turn counts and one dungeon.
  [docs/psp-vs-wii.md](psp-vs-wii.md) lists what changed and why.
- **Floor tables** (`barara_NN.bin`): SIR0 files with pointer lists. The PSP ones are
  little-endian; [tools/barara.py](../tools/barara.py) byte-swaps every field to big-endian. Which
  bytes are single bytes (not swapped) was learned from Wii/PSP file pairs that match. 38 tables
  are copied (`BARARA` in make.py).
- **The six PSP-only dungeons** (EXPSP1-6): their `dungeon.ini` rows (dungeon, monster, item and
  water tables) take the Wii's empty Versus Cave slot (d048, as on the PSP) and five new rows;
  sections are renumbered. `text.ini` gets their place names, `script_map.ini` and `rd_other.fsb`
  get MapIn/MapStart/MapOut entries (Portal lighting, and a return to the world map when the
  dungeon ends).

## Code patches

All new code lives in low memory that the game does not use (0x80002000 onward), which is why
Gecko/Ocarina cheats (which also use that area) crash it. For Riivolution it is written with
`<memory>` patches (every hook carries its `original` word, so Riivolution refuses a different
game build). For the ISO, [tools/dolpatch.py](../tools/dolpatch.py) adds one new text section to
`main.dol` at 0x80002000 and writes the same hooks.

### Extra dungeons ([tools/expsp_code.py](../tools/expsp_code.py), at 0x80002000)

1. The map table (0x803a9e00, 12-byte records) is copied to low memory with EXPSP1 in the COMBAT
   record and EXPSP2-6 appended, and its 9 lookups are repointed.
2. The hero menu's Portal becomes a list like the PSP's: Portal plus the six dungeons, greyed out
   when that hero isn't available.
3. Dungeon entry enforces the PSP rule: EXPSP1/2 Shiren only, 3/4 Asuka, 5/6 Sensei
   (PSP 0x149b5c).
4. Map start gives a Big Onigiri in the EXPSP dungeons, as on the PSP (PSP 0xfb1a0).

[docs/expsp-re-notes.md](expsp-re-notes.md) has the reverse-engineering notes.

### Attack-animation speed ([tools/atkspeed.py](../tools/atkspeed.py), cave 0x80002C00)

The PSP speeds up the player's attack: wind-up 2.0x (1.5x for double swords, 1.0x with the Iron
Hammer), hit-frame wait divided by that, follow-through 1.25x. Three hooks in the attack routine
(0x80101d4c, 0x80101f14, 0x80105eb4) do the same on the Wii.

### Walking speed ([tools/walkspeed.py](../tools/walkspeed.py))

A Wii step slides over 24 ticks (25 frames); the PSP's takes about 16 frames. The step now slides
over 15 ticks, and the per-tick velocity divides by 15.0 instead of 24.0, so the step stays smooth
instead of snapping at the end. Monsters use the same loop and keep pace.

### Fast Mode ([tools/wiifastmode.py](../tools/wiifastmode.py), cave 0x80002E00)

The "Pick-up Animation" option byte (options + 0x115) becomes Fast Mode, with the On/Off labels
swapped so the default (off) is the stock game. When on:

- messages: the log holds each line 8 frames instead of 16 (0x800b76bc),
- kills: the monster death fade lasts 12 frames instead of 48 (0x8012acb0),
- level-up: holding a direction ends the level-up pose (0x800b3c48),
- and the pick-up animation is off (the option's old effect).

## Save data

The Riivolution XML redirects the save to `/riivolution/save/shiren3psp` (cloned from the
existing save on first launch), so a save made in a new dungeon never reaches the retail game's
save. The ISO keeps the game ID RFSE and uses the normal save.
