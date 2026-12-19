# Wii "Fast Mode": the in-game option "Pick-up Animation" (options byte 3 = *(r13-0x61f0)+0x115,
# 1 = animation on, the default) becomes Fast Mode with its labels swapped: Fast Mode On = byte 0.
# The game itself only reads that byte for the pick-up animation (0x800ec0dc..0x800edd84), so Fast Mode also
# turns the pick-up animation off. With Fast Mode on (byte 0):
#   faster messages  0x800b76bc li r0,0x10 -> 8   (log hold per line, see wiifastmsg.py)
#   faster kills     0x8012acb0 li r17,0x30 -> 12 (monster death fade, see wiikillfade.py)
#   level-up skip    0x800b3c48 cmpwi r25,0: a held direction ends the level-up pose wait (see wiilvskip.py)
# Off: all three behave as stock. Cave at 0x80002E00 (after the attack-speed cave, ends 0x80002DDC).
import struct
CAVE=0x80002E00
MSG=0x800b76bc; KILL=0x8012acb0; LV=0x800b3c48
FADE=0x0c  # Fast Mode death fade frames (stock 0x30); ~matches Shiren 6
ORIG={MSG:(0x38000010,0x38000008),KILL:(0x3a200030,0x3a200018),LV:(0x2c190000,)}
def _b(frm,to,link=0): return 0x48000000|((to-frm)&0x3fffffc)|link
def lwz(rt,d,ra): return (32<<26)|(rt<<21)|(ra<<16)|(d&0xffff)
def lbz(rt,d,ra): return (34<<26)|(rt<<21)|(ra<<16)|(d&0xffff)
def li(rt,v): return (14<<26)|(rt<<21)|(v&0xffff)
OPT=-0x61f0; PICK=0x115
def build():
    w=[]; hooks=[]
    def here(): return CAVE+4*len(w)
    # faster messages (r3 is set to 2 right after; free to use here, cr0 not live)
    hooks.append((MSG,here()))
    w+=[lwz(3,OPT,13),lbz(0,PICK,3),li(3,2),0x2c000000,li(0,0x10),0x40820008,li(0,8)]
    w.append(_b(here(),MSG+4))
    # faster kills (cr0 holds cmpwi r27,0 for the next bne: use cr1)
    hooks.append((KILL,here()))
    w+=[lwz(17,OPT,13),lbz(17,PICK,17),0x2c910000,li(17,0x30),0x40860008,li(17,FADE)]
    w.append(_b(here(),KILL+4))
    # level-up skip (r0/r11 free here)
    hooks.append((LV,here()))
    w+=[lwz(11,OPT,13),lbz(0,PICK,11),0x2c000000,0x40820018,   # fast mode off -> stock compare
        0x3d608047,lwz(0,0x7f8c,11),0x7000000f,0x41820008,li(25,0),0x2c190000]
    w.append(_b(here(),LV+4))
    blob=b''.join(struct.pack('>I',x) for x in w)
    return blob,[(a,struct.pack('>I',_b(a,t))) for a,t in hooks]
def originals(): return {a:'%08X'%v[0] for a,v in ORIG.items()}
def ram():
    blob,hooks=build(); return [(CAVE,blob)]+hooks
if __name__=='__main__':
    blob,hooks=build(); print(hex(CAVE+len(blob)))
    import capstone; md=capstone.Cs(capstone.CS_ARCH_PPC,capstone.CS_MODE_32|capstone.CS_MODE_BIG_ENDIAN)
    for i in md.disasm(blob,CAVE): print('%08x  %s %s'%(i.address,i.mnemonic,i.op_str))
    for a,v in hooks: print(hex(a),v.hex())
