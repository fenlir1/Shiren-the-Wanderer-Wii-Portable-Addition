# English floor banners for the PSP (gr/sys/banner/banner_XX.gim, 512x64 DXT3).
# The English patch left them in Japanese. Source: the US Wii banners (same index order, 512x256
# CI8, 4/3 the PSP scale) read from the Wii body.dat; banner_100-105 (PSP-only dungeons) come from
# pspban/banner_1xx.png (tools/mkbanner_wiifont.py, Wii layout). banner_floornum: the 階 cell becomes the Wii "F".
# PSP DXT3 block (PPSSPP layout): u32 colour indices, u16 c0, u16 c1 (BGR565, red in low bits), u64 alpha.
import os,sys,struct,mmap
from PIL import Image
sys.path.insert(0,os.path.dirname(__file__))
from paths import W,WII_DIR
SRC=os.path.join(W,'en_x','gr','sys','banner'); DST=os.path.join(W,'merged','gr','sys','banner')

def c565(v): return ((v&31)*255//31,((v>>5)&63)*255//63,((v>>11)&31)*255//31)
def to565(c): return (round(c[0]*31/255))|(round(c[1]*63/255)<<5)|(round(c[2]*31/255)<<11)

def dec(d):
    hs,ref,fmt,order,w,h=struct.unpack('<6H',d[0x40:0x4c]); assert fmt==9
    data=d[0x40+hs:]; im=Image.new('RGBA',(w,h)); px=im.load(); i=0
    for by in range(0,h,4):
        for bx in range(0,w,4):
            bits,c0,c1=struct.unpack('<IHH',data[i:i+8]); al=struct.unpack('<Q',data[i+8:i+16])[0]; i+=16
            a0,a1=c565(c0),c565(c1)
            cols=[a0,a1,tuple((2*a+b)//3 for a,b in zip(a0,a1)),tuple((a+2*b)//3 for a,b in zip(a0,a1))]
            for k in range(16): px[bx+k%4,by+k//4]=cols[(bits>>2*k)&3]+(((al>>4*k)&15)*17,)
    return im

def encblock(p):
    al=0
    for k,(r,g,b,a) in enumerate(p): al|=round(a/17)<<4*k
    vis=[q[:3] for q in p if q[3]>=8] or [q[:3] for q in p]
    # endpoints: extremes along the axis of largest spread
    mean=[sum(c[j] for c in vis)/len(vis) for j in range(3)]
    ax=max(range(3),key=lambda j:max(c[j] for c in vis)-min(c[j] for c in vis))
    lo=min(vis,key=lambda c:c[ax]); hi=max(vis,key=lambda c:c[ax])
    e0,e1=to565(hi),to565(lo)
    if e0<e1: e0,e1=e1,e0
    a0,a1=c565(e0),c565(e1)
    cols=[a0,a1,tuple((2*a+b)//3 for a,b in zip(a0,a1)),tuple((a+2*b)//3 for a,b in zip(a0,a1))]
    bits=0
    for k,q in enumerate(p):
        best=min(range(4),key=lambda i:sum((q[j]-cols[i][j])**2 for j in range(3)))
        bits|=best<<2*k
    return struct.pack('<IHHQ',bits,e0,e1,al)

def enc(template,im):
    d=bytearray(template); hs,ref,fmt,order,w,h=struct.unpack('<6H',d[0x40:0x4c]); assert fmt==9 and im.size==(w,h)
    px=im.load(); i=0x40+hs
    for by in range(0,h,4):
        for bx in range(0,w,4):
            d[i:i+16]=encblock([px[bx+k%4,by+k//4] for k in range(16)]); i+=16
    return bytes(d)

def from_wii(src):
    # name + swoosh band of the Wii texture, scaled 3/4 into the PSP slot (swoosh at x 13..376)
    out=Image.new('RGBA',(512,64),(0,0,0,0))
    bb=src.crop((0,0,512,165)).getchannel('A').point(lambda v:255 if v>60 else 0).getbbox()
    if bb[3]<=124:
        out.alpha_composite(src.crop((15,58,499,122)).resize((363,48),Image.LANCZOS),(13,7))
    else:   # two-line Wii banner: shrink a little more so both lines fit the 64px strip
        band=src.crop((15,56,499,146)); w,h=round(484*62/90),62
        out.alpha_composite(band.resize((w,h),Image.LANCZOS),(13+(363-w)//2,1))
    return out

def recentre(fn):
    # The game cuts glyph n as u = 30*n .. 30*n+30 (EBOOT table 0x38c1f4), but the original strip
    # sits each glyph 4-6 px right of its slot, so every digit lost 2-4 px of its right edge on screen.
    # Centre each of the 11 glyphs (0-9, F) in its own 30 px slot.
    a=fn.getchannel('A').load(); w,h=fn.size; runs=[];s=None
    for x in range(w+1):
        c=x<w and any(a[x,y] for y in range(h))
        if c and s is None: s=x
        if not c and s is not None: runs.append((s,x)); s=None
    assert len(runs)==11,runs
    out=Image.new('RGBA',fn.size,(0,0,0,0))
    for i,(s,e) in enumerate(runs):
        g=fn.crop((s,0,e,h)); assert g.width<=30,(i,g.width)
        out.alpha_composite(g,(30*i+(30-g.width)//2,0))
    return out

def wii_banners():
    import wiiat3p as A, bannertex as B
    body=os.path.join(WII_DIR,'body.dat'); dire=os.path.join(WII_DIR,'direntry.dat')
    e=A.entries(dire); offs=sorted(set(v for n,v in e)); ent={}
    for n,v in e: ent.setdefault(n,v)
    f=open(body,'rb'); m=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ); res={}
    for k in range(100):
        n='banner_%02d.tex'%k; v=ent[n]; slot=offs[offs.index(v)+1]-v
        res['%02d'%k]=B.dec(A.decompress_stream(m[v:v+slot])[0])
    m.close(); f.close(); return res

def run():
    os.makedirs(DST,exist_ok=True); srcs=wii_banners()
    import mkbanner_wiifont; mkbanner_wiifont.main()   # six PSP-only names, set in the Wii banner font
    for k in range(100,106): srcs[str(k)]=Image.open(os.path.join(W,'pspban','banner_%d.png'%k)).convert('RGBA')
    for n,im in srcs.items():
        t=open(os.path.join(SRC,'banner_%s.gim'%n),'rb').read()
        open(os.path.join(DST,'banner_%s.gim'%n),'wb').write(enc(t,from_wii(im)))
    # floor number strip: digits stay; the 階 cell (x 300..340) gets the Wii "F" at 3/4 scale
    t=open(os.path.join(SRC,'banner_floornum.gim'),'rb').read(); fn=dec(t)
    fn.paste((0,0,0,0),(300,0,345,64))
    wf=srcs['00'].crop((400,160,440,230)); bb=wf.getchannel('A').getbbox(); wf=wf.crop(bb)
    g=wf.resize((round(wf.width*0.75),round(wf.height*0.75)),Image.LANCZOS)
    top=13+round((bb[1]+160-170)*0.75)
    fn.alpha_composite(g,(319-g.width//2,top))
    open(os.path.join(DST,'banner_floornum.gim'),'wb').write(enc(t,recentre(fn)))
    print('banners',len(srcs)+1)

if __name__=='__main__': run()
