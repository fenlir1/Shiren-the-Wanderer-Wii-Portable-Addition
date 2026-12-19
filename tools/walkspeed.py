# PSP walking speed for the Wii: shorter step slide.
# The walk routine (around 0x800bdfa4) loads the number of ticks a step slides over: li r29,24.
# One tick is one 60 Hz frame, so a Wii step takes 25 frames (0.42 s), timed in Dolphin.
# The PSP slides over 8 ticks at 30 Hz (16 frames, about 0.27 s). 15 ticks gives 16 frames on the Wii,
# with twice as many in-between positions as the PSP, so it stays smooth.
# Monsters move in the same loop, so they keep pace with Shiren, as on the PSP.
# Smoothness: each mover's per-tick velocity is set up (0x800bd870) as distance / 24.0 (the sdata2
# constant at -0x5ae0(r2)). With only 15 ticks a step covered 15/24 of the tile and then snapped the
# rest (a visible jump). Both divisions now load 15.0 from sdata2 (-0x7f20(r2) = 0x80567e80, a
# read-only constant), so every tick moves an even 1/15 of the tile.
import struct
TICKS=15
# (address, new word, original word)
PATCHES=[(0x800bdfa4,0x3BA00000|TICKS,0x3BA00018),   # li r29,24 -> 15 (ticks per step)
         (0x800bdfac,0x3BA00000|TICKS,0x3BA00018),
         (0x800bd980,0xC3E280E0,0xC3E2A520),           # lfs f31,-0x5ae0(r2) [24.0] -> -0x7f20(r2) [15.0]
         (0x800bdad0,0xC3C280E0,0xC3C2A520)]           # lfs f30,-0x5ae0(r2) [24.0] -> -0x7f20(r2) [15.0]
def build():
    return [(a,struct.pack('>I',w)) for a,w,o in PATCHES]
def originals():
    return {a:'%08X'%o for a,w,o in PATCHES}
