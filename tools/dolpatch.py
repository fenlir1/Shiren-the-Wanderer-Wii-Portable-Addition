# Make a patched main.dol: one new text section at 0x80002000 holding the PSP extra-dungeon block
# (expsp_code.py) and the attack-speed cave (atkspeed.py at 0x80002C00), plus all hooks and the
# PSP walking speed (walkspeed.py) and the in-game Fast Mode option (wiifastmode.py, cave 0x80002E00).
# usage: python dolpatch.py <original main.dol> <out main.dol>
import struct,sys,os
sys.path.insert(0,os.path.dirname(__file__)); import atkspeed,expsp_code,walkspeed,wiifastmode
src,dst=sys.argv[1:3]
d=bytearray(open(src,'rb').read())
off=list(struct.unpack('>18I',d[0:72])); va=list(struct.unpack('>18I',d[72:144])); sz=list(struct.unpack('>18I',d[144:216]))
cave,hooks=atkspeed.build()
eblob,ehooks,_=expsp_code.build()
assert expsp_code.BASE+len(eblob)<=atkspeed.CAVE
fblob,fhooks=wiifastmode.build(); assert atkspeed.CAVE+len(cave)<=wiifastmode.CAVE
sec=bytearray(wiifastmode.CAVE-expsp_code.BASE+len(fblob)); sec[0:len(eblob)]=eblob
sec[atkspeed.CAVE-expsp_code.BASE:atkspeed.CAVE-expsp_code.BASE+len(cave)]=cave; sec[wiifastmode.CAVE-expsp_code.BASE:]=fblob
sec+=b'\0'*((-len(sec))%32)
slot=next(i for i in range(7) if sz[i]==0)
pos=len(d)+((-len(d))%32); d+=b'\0'*(pos-len(d))+sec
off[slot],va[slot],sz[slot]=pos,expsp_code.BASE,len(sec)
def v2o(v):
    for i in range(18):
        if sz[i] and va[i]<=v<va[i]+sz[i]: return off[i]+v-va[i]
for a,w in hooks+[(a,v) for a,v,o in ehooks]+walkspeed.build()+fhooks: o=v2o(a); d[o:o+4]=w
d[0:72]=struct.pack('>18I',*off); d[72:144]=struct.pack('>18I',*va); d[144:216]=struct.pack('>18I',*sz)
open(dst,'wb').write(d); print('section',slot,hex(len(sec)),'hooks',len(hooks)+len(ehooks))
