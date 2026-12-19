# Convert PSP (little-endian) barara SIR0 floor tables to Wii (big-endian).
import struct,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import sir0
BYTEMAP=set(range(0,24))|set(range(28,32))|set(range(36,44))   # learned from Wii/PSP pairs
def is_u32list(b,s,e):
    o=s; last=-1; n=0
    while o+4<=e:
        v=struct.unpack('<I',b[o:o+4])[0]
        if v==0xffffffff: return n>0
        if v>>24: return False
        if v<last: return False
        last=v; o+=4; n+=1
    return False
def convert(p,bytemap=None):
    bytemap=BYTEMAP if bytemap is None else bytemap
    root,plist,ps=sir0.ptrs(p,False)
    out=bytearray(p)
    def sw(o,n):
        out[o:o+n]=p[o:o+n][::-1]
    sw(4,4); sw(8,4)
    pset=set(ps)
    rows=[]; o=root
    while o<plist and o in pset:
        sw(o,4); o+=4
    rootend=o
    v=lambda o:struct.unpack('<I',p[o:o+4])[0]
    cols={}
    for i,q in enumerate(range(root,rootend,4)):
        cols.setdefault(v(q),i%3)
    tg=sorted(t for t in cols if t<root)
    for i,t in enumerate(tg):
        e=tg[i+1] if i+1<len(tg) else root
        if is_u32list(p,t,e):
            for q in range(t,e-3,4): sw(q,4)
            continue
        # u16 format; find ffff terminator of pair list for record tails
        q=t
        while q+2<=e:
            sw(q,2); 
            if p[q:q+2]==b'\xff\xff' and cols[t]==0:
                # fixed tail follows
                base=q+2; r=base
                while r+2<=e and p[r:r+2]!=b'\xaa\xaa':
                    rel=r-base
                    if rel in bytemap: r+=1; continue
                    if rel+1 in bytemap: r+=1; continue
                    sw(r,2); r+=2
                q=r; break
            q+=2
        # remaining (after record) left as is (aaaa padding)
        while q+2<=e:
            if p[q:q+2]!=b'\xaa\xaa': sw(q,2)
            q+=2
    return bytes(out)
