# Wii port of the PSP player attack-speed change (RFSE main.dol).
# PSP (EBOOT 0x88000-0x8b800) sets the attacker's motion speed when the attacker is a player
# character (monster id 497-499):
#   wind-up (until the hit frame): 2.0x, or 1.5x for attack_sword_dbl (1.0x with Iron Hammer, item 239)
#   hit-frame wait is divided by that speed
#   follow-through: 1.25x, or 1.0x for attack_sword_dbl
#   the weapon trail effect gets the same speed; speed is reset to 1.0 when the attack routine ends.
# Wii hooks (attack routine 0x80101040..0x80105f..):
#   H1 @0x80101d4c  (mr r14,r3  after the "hit" frame lookup)
#   H2 @0x80101f14  (lwz r3,0x250(r1) after the hit-frame wait)
#   H3 @0x80105eb4  (li r0,0x1a48  = function epilogue)
# Code cave at 0x80002C00 (0x80001800 gets a loader stub header) (low-memory area unused by the game).
import struct,sys,os

CAVE=0x80002C00
SETSPEED=0x80172f1c   # (r3=chara, f1=speed)
FXSPEED=0x80166aa0    # (r3=effect mgr, r4=&handle, f1=speed)
GETID=0x80172210      # (r3=chara) -> monster id
STRCMP=0x802ce8dc
ITEMID=0x8017e24c     # (r3=item) -> item id
DBLSTR=0x803afe6f     # "attack_sword_dbl"

def r(n): return n
def D(op,rt,ra,imm): return (op<<26)|(rt<<21)|(ra<<16)|(imm&0xffff)
def X(op,rt,ra,rb,xo,rc=0): return (op<<26)|(rt<<21)|(ra<<16)|(rb<<11)|(xo<<1)|rc
class A:
    def __init__(s,base): s.base=base; s.w=[]; s.lab={}; s.fix=[]
    def pc(s): return s.base+4*len(s.w)
    def L(s,n): s.lab[n]=s.pc()
    def e(s,w): s.w.append(w&0xffffffff)
    # integer
    def li(s,rt,v): s.e(D(14,rt,0,v))
    def lis(s,rt,v): s.e(D(15,rt,0,v))
    def addi(s,rt,ra,v): s.e(D(14,rt,ra,v))
    def lwz(s,rt,d,ra): s.e(D(32,rt,ra,d))
    def stw(s,rt,d,ra): s.e(D(36,rt,ra,d))
    def lfs(s,ft,d,ra): s.e(D(48,ft,ra,d))
    def stfs(s,ft,d,ra): s.e(D(52,ft,ra,d))
    def lfd(s,ft,d,ra): s.e(D(50,ft,ra,d))
    def stfd(s,ft,d,ra): s.e(D(54,ft,ra,d))
    def mr(s,ra,rs): s.e(X(31,rs,ra,rs,444))
    def cmpwi(s,ra,v): s.e(D(11,0,ra,v))
    def cmplwi(s,ra,v): s.e(D(10,0,ra,v))
    def clrlwi(s,ra,rs,n): s.e((21<<26)|(rs<<21)|(ra<<16)|(0<<11)|(n<<6)|(31<<1))
    def fsub(s,ft,fa,fb): s.e((63<<26)|(ft<<21)|(fa<<16)|(fb<<11)|(20<<1))
    def fdiv(s,ft,fa,fb): s.e((63<<26)|(ft<<21)|(fa<<16)|(fb<<11)|(18<<1))
    def fctiwz(s,ft,fb): s.e((63<<26)|(ft<<21)|(fb<<11)|(15<<1))
    # branches
    def b(s,t,link=0):
        if isinstance(t,str): s.fix.append((len(s.w),t,'b',link)); s.e(0)
        else: s.e((18<<26)|((t-s.pc())&0x3fffffc)|link)
    def bl(s,t): s.b(t,1)
    def bc(s,bo,bi,t):
        s.fix.append((len(s.w),t,'bc',(bo,bi))); s.e(0)
    def beq(s,t): s.bc(12,2,t)
    def bne(s,t): s.bc(4,2,t)
    def blt(s,t): s.bc(12,0,t)
    def bgt(s,t): s.bc(12,1,t)
    def done(s):
        for i,t,k,x in s.fix:
            a=s.base+4*i; d=s.lab[t]-a
            if k=='b': s.w[i]=(18<<26)|(d&0x3fffffc)|x
            else: s.w[i]=(16<<26)|(x[0]<<21)|(x[1]<<16)|(d&0xfffc)
        return b''.join(struct.pack('>I',w) for w in s.w)

def branch(src,dst): return struct.pack('>I',(18<<26)|((dst-src)&0x3fffffc))

def build():
    # data block
    F20,F15,F125,F10,OBJ,SP1,SP2,TMP,MAGIC,SAVR3=0x00,0x04,0x08,0x0c,0x10,0x14,0x18,0x20,0x28,0x30
    data=bytearray(0x40)
    struct.pack_into('>ffff',data,0,2.0,1.5,1.25,1.0)
    struct.pack_into('>II',data,MAGIC,0x43300000,0)
    a=A(CAVE+len(data))
    HI=CAVE>>16; LO=CAVE&0xffff  # 0x8000,0x1800 -> use r12 = CAVE
    def base(): a.lis(12,HI); a.addi(12,12,LO)
    # ---- H1
    a.L('H1')
    a.mr(14,3)
    base(); a.li(0,0); a.stw(0,OBJ,12)
    a.mr(3,15); a.bl(GETID)
    a.clrlwi(3,3,16); a.addi(3,3,-0x1f1); a.cmplwi(3,2); a.bgt('done1')
    base(); a.stw(15,OBJ,12)
    a.lfs(1,F20,12); a.stfs(1,SP1,12); a.lfs(1,F125,12); a.stfs(1,SP2,12)
    a.lwz(3,0x248,1); a.cmpwi(3,0); a.beq('set1')
    a.lis(4,(DBLSTR+0x8000)>>16); a.addi(4,4,DBLSTR&0xffff); a.bl(STRCMP)
    a.cmpwi(3,0); a.bne('set1')
    base(); a.lfs(1,F15,12); a.stfs(1,SP1,12); a.lfs(1,F10,12); a.stfs(1,SP2,12)
    a.cmpwi(16,0); a.beq('set1')
    a.mr(3,16); a.bl(ITEMID); a.clrlwi(3,3,16); a.cmplwi(3,0xef); a.bne('set1')
    base(); a.lfs(1,F10,12); a.stfs(1,SP1,12)
    a.L('set1')
    base(); a.lfs(1,SP1,12); a.mr(3,15); a.bl(SETSPEED)
    a.cmpwi(22,0); a.blt('div1')
    base(); a.lfs(1,SP1,12); a.lwz(3,-0x60a8,13); a.addi(4,1,0x240); a.bl(FXSPEED)
    a.L('div1')
    base(); a.lis(0,0x4330); a.stw(0,TMP,12); a.stw(14,TMP+4,12)
    a.lfd(0,TMP,12); a.lfd(2,MAGIC,12); a.fsub(0,0,2)
    a.lfs(1,SP1,12); a.fdiv(0,0,1); a.fctiwz(0,0); a.stfd(0,TMP,12); a.lwz(14,TMP+4,12)
    a.L('done1')
    a.cmplwi(25,2)
    a.b(0x80101d50)
    # ---- H2
    a.L('H2')
    base(); a.lwz(3,OBJ,12); a.cmpwi(3,0); a.beq('done2')
    a.lfs(1,SP2,12); a.bl(SETSPEED)
    a.cmpwi(22,0); a.blt('done2')
    base(); a.lfs(1,SP2,12); a.lwz(3,-0x60a8,13); a.addi(4,1,0x240); a.bl(FXSPEED)
    a.L('done2')
    a.lwz(3,0x250,1)
    a.b(0x80101f18)
    # ---- H3
    a.L('H3')
    base(); a.stw(3,SAVR3,12); a.lwz(3,OBJ,12); a.cmpwi(3,0); a.beq('done3')
    a.li(0,0); a.stw(0,OBJ,12); a.lfs(1,F10,12); a.bl(SETSPEED)
    a.L('done3')
    base(); a.lwz(3,SAVR3,12)
    a.li(0,0x1a48)
    a.b(0x80105eb8)
    code=a.done()
    cave=bytes(data)+code
    hooks=[(0x80101d4c,branch(0x80101d4c,a.lab['H1'])),(0x80101f14,branch(0x80101f14,a.lab['H2'])),(0x80105eb4,branch(0x80105eb4,a.lab['H3']))]
    return cave,hooks

if __name__=='__main__':
    cave,hooks=build()
    print('cave bytes',hex(len(cave)))
    sys.path.insert(0,os.path.dirname(__file__)); import ppcdis
    # check originals at hook sites
    for a,_ in hooks: print(hex(a),ppcdis.dis(a,a+4))
    md=ppcdis.md
    for i in md.disasm(cave[0x40:],CAVE+0x40): print('%08x  %s %s'%(i.address,i.mnemonic,i.op_str))
