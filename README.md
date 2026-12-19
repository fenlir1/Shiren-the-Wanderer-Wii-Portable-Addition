# Shiren the Wanderer (Wii) Portable Addition

A fan patch for **Shiren the Wanderer** (Wii, US, RFSE) that brings over what the PSP version,
*Fuurai no Shiren 3 Portable*, added. It also adds an optional Fast Mode.

## Highlights

- The six PSP-only dungeons (Kokoha Shiren and the rest), reached through the Portal
- PSP balance changes (boss HP and more) and the PSP's floor layouts
- PSP attack-animation and walking speed
- **Fast Mode** (Options > Dungeons, replaces "Pick-up Animation"): faster messages, faster kills,
  hold a direction to skip the level-up pose. Off plays exactly like the original.
- English floor banners for the new dungeons, in the Wii's own banner font
- Riivolution keeps your save separate from the unpatched game

**Status:** v1.0, tested on a real Wii through Riivolution and in Dolphin.

The full details and install notes are in [docs/release-readme.txt](docs/release-readme.txt).

## Just want to play?

Get the Riivolution patch from the [Releases](../../releases) page and follow
[docs/release-readme.txt](docs/release-readme.txt):

- **Real Wii:** copy the `riivolution` and `shiren3psp` folders to the root of your SD card and
  start the game from Riivolution.
- **Dolphin:** copy both folders into `Load/Riivolution/` in your Dolphin user folder, then
  right-click the game and choose *Start with Riivolution Patches*.

You need your own US copy of Shiren the Wanderer. Your save is kept separate from the
unpatched game. Don't use cheat codes (Gecko/Ocarina) with this patch: they use the same memory
as the patch's new code.

**You don't need anything else in this repo.** Everything below is only for people who want to
rebuild the patch or keep working on it.

---

# For developers: rebuilding or continuing the work

This repo holds the tools and the edits that produce the patch. It contains **no game data**:
to rebuild, you supply your own copies of the games.

## What you need

| What | Put it at | MD5 |
|---|---|---|
| The US Wii disc (RFSE), extracted (the whole disc: `DATA/sys`, `DATA/files`, `DATA/disc`, ...) | `input/wii_disc/` | `DATA/sys/main.dol`: `3f98e1fb89908b859dd62873e62db766`<br>`DATA/files/body.dat`: `735a7513c410c2e733fd23a8ec3dd637`<br>`DATA/files/direntry.dat`: `34a5988e49b6b81c41ac64d2d8f67a5a` |
| The Japanese PSP ISO (ULJS00239). Only its data archive is read. | `input/jp.iso` | `PSP_GAME/USRDIR/F4_DATA.cpk`: `198064c2da150d9bf12d615c53485a3c` |

To extract the Wii disc, use `wit` from [Wiimms ISO Tools](https://wit.wiimm.de/):
`wit extract RFSE.iso input/wii_disc`. The result must contain `input/wii_disc/DATA/sys/main.dol`.

Software: Python 3.10 or newer, then

```
pip install -r requirements.txt
```

For the ISO step, `wit` must be on your PATH, or set `SHIREN_WIT` to its full path.

## Building

```
python make.py all
```

| Step | What it does |
|---|---|
| `python make.py extract` | Checks the MD5s, unpacks the PSP floor tables and ini files, and the Wii files the build changes. |
| `python make.py mod` | Makes the changed Wii files in `work/wii_mod/` and the six new floor banners. |
| `python make.py riivolution` | Writes the Riivolution patch: `out/riivolution/shiren3psp.xml` and `out/shiren3psp/`. |
| `python make.py iso` | Applies everything to a copy of the disc, patches `main.dol`, and writes `out/Shiren the Wanderer (Wii) Portable Addition.iso`. |

The build is deterministic. With unchanged inputs the Riivolution patch is byte-identical to the
release, and the ISO MD5 is `dfadbdb53019e4be792d7d1145f9a813` (`make.py iso` says so). After
you change something, a different MD5 is expected.

## Where to make changes

| To change | Edit |
|---|---|
| Which PSP balance changes are ported | `PORT` in [tools/wiiport.py](tools/wiiport.py) |
| The six PSP-only dungeons (data) | [tools/expsp_ini.py](tools/expsp_ini.py), [tools/expsp_data.py](tools/expsp_data.py) |
| The six PSP-only dungeons (code: map table, Portal menu, hero rules) | [tools/expsp_code.py](tools/expsp_code.py) |
| PSP floor tables | `BARARA` in [make.py](make.py), converter in [tools/barara.py](tools/barara.py) |
| Attack-animation speed | [tools/atkspeed.py](tools/atkspeed.py) |
| Walking speed | [tools/walkspeed.py](tools/walkspeed.py) |
| Fast Mode (code / menu text) | [tools/wiifastmode.py](tools/wiifastmode.py) / `TEXT_EDITS` in [make.py](make.py) |
| Riivolution XML and payload layout | [tools/wiibuild.py](tools/wiibuild.py) |
| `main.dol` for the ISO | [tools/dolpatch.py](tools/dolpatch.py) |

[docs/HOW-IT-WORKS.md](docs/HOW-IT-WORKS.md) explains each part. [docs/psp-vs-wii.md](docs/psp-vs-wii.md)
compares the two versions, and [docs/expsp-re-notes.md](docs/expsp-re-notes.md) has the
reverse-engineering notes for the extra dungeons.

## Contributing

Before sending a change, run `python make.py all` and check it still builds. If the change is
meant to alter the game, note the new ISO MD5 in `make.py` and in this README.

## Credits

- **Fenlir**: project lead and testing (including on a real Wii).
- Fixes, code patches and tooling developed with **Claude** (Anthropic).
- Uses data from *Fuurai no Shiren 3 Portable* (Spike Chunsoft) and *Shiren the Wanderer* (Wii).
