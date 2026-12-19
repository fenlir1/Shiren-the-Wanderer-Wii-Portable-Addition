Shiren the Wanderer (Wii) Portable Addition
===========================================
Fan patch for Shiren the Wanderer (Wii, US, RFSE) that brings over the PSP version's additions.

What it changes
- PSP extras: the six PSP-only dungeons (via the Portal), PSP attack-animation and walking speed.
- Fast Mode: the in-game option "Pick-up Animation" (Options > Dungeons) is now "Fast Mode".
  Off (the default) plays exactly like the original game. On:
    * faster messages: when the message log is full, each new line waits 0.13 s instead of 0.27 s
    * faster kills: defeated monsters fade out in 0.2 s instead of 0.8 s
    * level-up skip: hold any direction during the level-up pose to skip it
    * no pick-up animation (that option's old effect)
  After changing it, press A and answer Yes to "Are these settings okay?" so it is saved.

Riivolution (real Wii or Dolphin)
- Real Wii: copy the "riivolution" and "shiren3psp" folders to the root of your SD card.
- Dolphin: copy both folders into Load/Riivolution/ in your Dolphin user folder, then
  right-click the game > Start with Riivolution Patches.
- In Riivolution, enable the options under "Shiren the Wanderer (Wii) Portable Addition".
- Your save is kept separate: on first launch Riivolution copies your existing
  save to /riivolution/save/shiren3psp on the SD card, and the patched game only
  uses that copy (on Dolphin: Load/Riivolution/riivolution/save/shiren3psp).
  Your original save is not touched. This applies while "PSP changes" is enabled;
  with only the speed options on, the game uses your normal save.
- Fast Mode comes with "PSP changes" (it needs the new menu text).

Patched ISO (USB loaders / Dolphin)
- The ISO keeps the game ID RFSE, so it uses the SAME save as the original game.
  Back up your save first. A save made inside one of the six new dungeons may not
  load in the unpatched game.

Do not use cheat codes (Gecko/Ocarina) with this patch. The cheat handler uses
the same low memory area as the patch's new code and the game will crash.
