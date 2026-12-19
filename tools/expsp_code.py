# Wii (RFSE) code for the PSP extra dungeons EXPSP1-6.
#  1. Map table (0x803a9e00, 12-byte records {s16 id, s16 banner, name, place}) is copied to low memory:
#     COMBAT record -> DUNGEON_EXPSP1 (as on PSP), EXPSP2-6 appended (ids 0x91-0x95), banners 100-105.
#     All 9 lis/addi pairs in the lookup functions 0x8011b914-0x8011bb5c are repointed.
#  2. Hero menu "Portal": a choice list (Portal + the six dungeons) like the PSP's Dokodemo submenu.
#     Shiren/Asuka/Sensei dungeons are greyed when that hero is not available (same rule as the PSP).
#     The confirm text becomes "Enter <place>?" and the chosen DUNGEON_xxx is entered.
#  3. Dungeon entry (0x800e7078): EXPSP1/2 Shiren only, 3/4 Asuka only, 5/6 Sensei only (PSP 0x149b5c).
#  4. Map start (0x8008dbd8): EXPSP dungeons give a Big Onigiri like SD005E (PSP 0xfb1a0).
import struct,os,sys
sys.path.insert(0,os.path.dirname(__file__))
from atkspeed import A as _A, D, X, branch
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import W as ROOT, DOL
BASE=0x80002000          # map table, strings, code (up to 0x80002C00 where the attack-speed cave starts)
LIST=0x80001900          # runtime-only choice list buffer (0x200)
MAPTAB=0x803a9e00
STRNCMP=0x802ce9f8; SPRINTF=0x80008d64; GETTEXT=0x8002c798; GETVAR=0x80039384
LIST_INIT=0x80020080; LIST_ADD=0x800202d4; QUESTION=0x8002e924
POOL=0x803a6f64
DW_SHIREN,DW_HEROSET,DW_ASKA,DW_SENSEI=POOL+0x7b8,POOL+0x7c2,POOL+0x7cd,POOL+0x7d5
DOKODEMO=POOL+0x1fe      # "DOKODEMO"
class A(_A):
    def lbz(s,rt,d,ra): s.e(D(34,rt,ra,d))
    def stb(s,rt,d,ra): s.e(D(38,rt,ra,d))
    def lwzx(s,rt,ra,rb): s.e(X(31,rt,ra,rb,23))
    def slwi(s,ra,rs,n): s.e((21<<26)|(rs<<21)|(ra<<16)|(n<<11)|(0<<6)|((31-n)<<1))
    def mflr(s,rt): s.e(X(31,rt,8,0,339)|(0<<11)) if False else s.e((31<<26)|(rt<<21)|(0x100<<11)|(339<<1))
    def mtlr(s,rt): s.e((31<<26)|(rt<<21)|(0x100<<11)|(467<<1))
    def blr(s): s.e(0x4e800020)
    def crclr6(s): s.e(0x4cc63182)
    def stwu(s,rt,d,ra): s.e(D(37,rt,ra,d))
    def la(s,rt,v): s.lis(rt,(v+0x8000)>>16); s.addi(rt,rt,v&0xffff)
    def ble(s,t): s.bc(4,1,t)
    def bge(s,t): s.bc(4,0,t)
def rd(a,n):
    d=open(DOL,'rb').read(); off=struct.unpack('>18I',d[0:72]); va=struct.unpack('>18I',d[72:144]); sz=struct.unpack('>18I',d[144:216])
    for i in range(18):
        if sz[i] and va[i]<=a<va[i]+sz[i]: return d[off[i]+a-va[i]:off[i]+a-va[i]+n]
def build():
    blob=bytearray();
    def at(): return BASE+len(blob)
    def put(b,align=4):
        while len(blob)%align: blob.append(0)
        a=at(); blob.extend(b); return a
    # --- map table
    recs=[]; o=MAPTAB
    while True:
        r=rd(o,12); i=struct.unpack('>h',r[:2])[0]
        if i==0x3e7: term=r; break
        recs.append(bytearray(r)); o+=12
    tabsize=12*(len(recs)+5+1)
    put(b'\0'*tabsize); tab0=BASE
    strs={}
    for n in range(1,7):
        strs['D%d'%n]=put(b'DUNGEON_EXPSP%d\0'%n,1)
        strs['P%d'%n]=put(b'PlaceName.EXPSP%d\0'%n,1)
    strs['PD']=put(b'PlaceName.DOKODEMO\0',1)
    strs['FMT1']=put(b'DUNGEON_%s\0',1)
    strs['FMT2']=put(b'Enter %s?\0',1)
    strs['ASK']=put(b'Which dungeon?\0',1)
    ORDER=(1,3,5,2,4,6)  # PSP menu order: Kokoha Shiren, Sokoha Asuka, Mukouha Sensei, Kokodemo..., Sokodemo..., Mukoudemo...
    keytab=put(b''.join(struct.pack('>I',a) for a in [strs['PD']]+[strs['P%d'%n] for n in ORDER]))
    suftab=put(b''.join(struct.pack('>I',a) for a in [DOKODEMO]+[strs['D%d'%n]+8 for n in ORDER]))
    found=False
    for r in recs:
        nm=struct.unpack('>I',r[4:8])[0]
        if rd(nm,15)==b'DUNGEON_COMBAT\0':
            struct.pack_into('>hhII',r,0,struct.unpack('>h',r[:2])[0],100,strs['D1'],strs['P1']); found=True
    assert found
    for n in range(2,7): recs.append(bytearray(struct.pack('>hhII',0x8f+n,99+n,strs['D%d'%n],strs['P%d'%n])))
    blob[0:tabsize]=b''.join(recs)+term
    # --- code
    while len(blob)%4: blob.append(0)
    a=A(at())
    # SEL: called from 0x800e4364 (caller sp = our r1+0x40). returns index 0..6 or -1
    a.L('SEL')
    a.stwu(1,-0x40,1); a.mflr(0); a.stw(0,0x44,1)
    for k,rg in enumerate((31,30,29,28)): a.stw(rg,0x3c-4*k,1)
    a.addi(31,1,0x40); a.la(30,LIST)
    a.mr(3,30); a.bl(LIST_INIT)
    a.li(29,0)
    a.L('addl')
    a.la(3,keytab); a.slwi(0,29,2); a.lwzx(4,3,0)
    a.lwz(3,-0x60f8,13); a.bl(GETTEXT)
    a.mr(4,3); a.mr(3,30); a.bl(LIST_ADD)
    a.addi(29,29,1); a.cmpwi(29,7); a.blt('addl')
    for h,var in enumerate((DW_SHIREN,DW_ASKA,DW_SENSEI)):
        a.lwz(3,-0x6310,13); a.la(4,var); a.li(5,0); a.bl(GETVAR); a.clrlwi(3,3,16); a.cmpwi(3,0); a.bne('ok%d'%h)
        a.lwz(3,-0x6310,13); a.la(4,DW_HEROSET); a.li(5,0); a.bl(GETVAR); a.clrlwi(3,3,16); a.cmpwi(3,h); a.beq('ok%d'%h)
        a.li(0,0); a.stb(0,0x2a+0x34*(1+h),30); a.stb(0,0x2a+0x34*(4+h),30)  # +2 = enabled flag (0 = greyed)
        a.L('ok%d'%h)
    # QUESTION's 5-word struct at LIST+0x14: zero words 0-3 like the game's own caller (0x800e4514), then the list pointer
    a.li(0,0); a.stw(0,0x14,30); a.stw(0,0x18,30); a.stw(0,0x1c,30); a.stw(0,0x20,30)
    a.addi(0,30,0x28); a.stw(0,0x24,30)
    a.la(3,strs['ASK']); a.addi(4,30,0x14); a.mr(5,17); a.li(6,1); a.li(7,1); a.li(8,0); a.li(9,2); a.bl(QUESTION)
    a.addi(29,3,-1); a.cmplwi(29,6); a.bgt('cancel')
    a.la(3,suftab); a.slwi(0,29,2); a.lwzx(5,3,0)
    a.addi(3,31,0x1a0); a.la(4,strs['FMT1']); a.crclr6(); a.bl(SPRINTF)
    a.la(3,keytab); a.slwi(0,29,2); a.lwzx(4,3,0); a.lwz(3,-0x60f8,13); a.bl(GETTEXT); a.mr(5,3)
    a.addi(3,31,0x220); a.la(4,strs['FMT2']); a.crclr6(); a.bl(SPRINTF)
    a.mr(3,29); a.b('out')
    a.L('cancel'); a.li(3,-1)
    a.L('out')
    for k,rg in enumerate((31,30,29,28)): a.lwz(rg,0x3c-4*k,1)
    a.lwz(0,0x44,1); a.mtlr(0); a.addi(1,1,0x40); a.blr()
    # HERO: replaces 'cmpwi r17,0' at 0x800e7254 (r15 = dungeon name)
    a.L('HERO')
    a.mr(3,15); a.la(4,strs['D1']); a.li(5,13); a.bl(STRNCMP)
    a.cmpwi(3,0); a.bne('hdone')
    a.lbz(3,13,15); a.li(23,0); a.li(27,0); a.li(26,0); a.li(25,0)
    a.cmpwi(3,ord('2')); a.bgt('h34'); a.li(27,1); a.b('hdone')
    a.L('h34'); a.cmpwi(3,ord('4')); a.bgt('h56'); a.li(26,1); a.b('hdone')
    a.L('h56'); a.li(25,1)
    a.L('hdone'); a.cmpwi(17,0); a.b(0x800e7258)
    # ONI: replaces 'bne 0x8008dc9c' at 0x8008dbe8 (cr0 = strcmp(map,"DUNGEON_SD005E")), r16 = map name
    a.L('ONI'); a.beq('give')
    a.mr(3,16); a.la(4,strs['D1']); a.li(5,13); a.bl(STRNCMP); a.cmpwi(3,0); a.beq('give')
    a.b(0x8008dc9c)
    a.L('give'); a.b(0x8008dbec)
    code=a.done(); blob.extend(code)
    assert BASE+len(blob)<=0x80002C00,hex(BASE+len(blob))
    L=a.lab
    def w(x): return struct.pack('>I',x)
    hooks=[
        (0x800e4364,w((18<<26)|((L['SEL']-0x800e4364)&0x3fffffc)|1)),
        (0x800e4368,w(D(11,0,3,0))),
        (0x800e436c,w((16<<26)|(12<<21)|(0<<16)|((0x800e444c-0x800e436c)&0xfffc))),
        (0x800e4370,branch(0x800e4370,0x800e4394)),
        (0x800e43e4,w(D(14,4,28,0x1de))),
        (0x800e43e8,w(D(14,5,1,0x1a0))),
        (0x800e7254,branch(0x800e7254,L['HERO'])),
        (0x8008dbe8,branch(0x8008dbe8,L['ONI'])),
    ]
    # map table base: lis rX,-0x7fc5 / addi rX,rX,-0x6200  ->  0x80002000
    for hi,lo in [(0x8011b924,0x8011b928),(0x8011b960,0x8011b964),(0x8011b9e8,0x8011b9ec),(0x8011ba24,0x8011ba28),
                  (0x8011ba90,0x8011ba94),(0x8011bacc,0x8011bad0),(0x8011bb10,0x8011bb18),(0x8011bb2c,0x8011bb30),(0x8011bb50,0x8011bb5c)]:
        h=struct.unpack('>I',rd(hi,4))[0]; l=struct.unpack('>I',rd(lo,4))[0]
        assert h>>26==15 and (h&0xffff)==0x803b and l>>26==14 and (l&0xffff)==0x9e00,(hex(hi),hex(h),hex(l))
        hooks.append((hi,w((h&0xffff0000)|((tab0+0x8000)>>16)))); hooks.append((lo,w((l&0xffff0000)|(tab0&0xffff))))
    hooks=[(x,v,rd(x,4)) for x,v in hooks]
    return bytes(blob),hooks,L
if __name__=='__main__':
    blob,hooks,L=build()
    print('block',hex(BASE),hex(len(blob)),{k:hex(v) for k,v in L.items() if k in('SEL','HERO','ONI')})
    import ppcdis
    for x,v,o in hooks: print(hex(x),o.hex(),'->',v.hex())
    cs=L['SEL']-BASE
    for i in ppcdis.md.disasm(blob[cs:],L['SEL']): print('%08x  %s %s'%(i.address,i.mnemonic,i.op_str))
