# Wii banner_XX.tex (SIR0 wrapper, CI8 512x256, RGB5A3 palette) <-> PNG
#   python bannertex.py dec in.tex out.png
#   python bannertex.py enc template.tex in.png out.tex   (keeps template layout, requantizes to <=16/256 colors)
import sys,struct
from PIL import Image
def rgb5a3(v):
    if v&0x8000:
        r=(v>>10)&31; g=(v>>5)&31; b=v&31; return (r*255//31,g*255//31,b*255//31,255)
    a=(v>>12)&7; r=(v>>8)&15; g=(v>>4)&15; b=v&15; return (r*17,g*17,b*17,a*255//7)
def to5a3(c):
    r,g,b,a=c
    if a>=0xe0: return 0x8000|((r>>3)<<10)|((g>>3)<<5)|(b>>3)
    return ((a>>5)<<12)|((r>>4)<<8)|((g>>4)<<4)|(b>>4)
def hdr(d):
    w,h,fmt,pfmt,_=struct.unpack('>5I',d[0x20:0x34]); return w,h,fmt,pfmt,256
def dec(d):
    w,h,fmt,pfmt,npal=hdr(d); assert fmt==9
    img=d[0x40:0x40+w*h]; po=0x40+w*h
    pal=[rgb5a3(struct.unpack('>H',d[po+2*i:po+2*i+2])[0]) for i in range(npal)]
    im=Image.new('RGBA',(w,h)); px=im.load(); i=0
    for ty in range(0,h,4):
        for tx in range(0,w,8):
            for y in range(4):
                for x in range(8):
                    px[tx+x,ty+y]=pal[img[i]] if img[i]<npal else (255,0,255,255); i+=1
    return im
def enc(d,im):
    w,h,fmt,pfmt,npal=hdr(d)
    im=im.convert('RGBA').resize((w,h))
    # quantize to npal colors including alpha
    q=im.quantize(colors=npal,method=Image.Quantize.FASTOCTREE)
    palette=q.getpalette(rawmode='RGBA')[:npal*4] if hasattr(q,'getpalette') else None
    idx=q.load()
    pal=[tuple(palette[4*i:4*i+4]) for i in range(npal)]
    out=bytearray(d); i=0x40
    for ty in range(0,h,4):
        for tx in range(0,w,8):
            for y in range(4):
                for x in range(8):
                    out[i]=idx[tx+x,ty+y]; i+=1
    po=0x40+w*h
    for k,c in enumerate(pal): struct.pack_into('>H',out,po+2*k,to5a3(c))
    return bytes(out)
if __name__=='__main__':
    if sys.argv[1]=='dec': dec(open(sys.argv[2],'rb').read()).save(sys.argv[3])
    else: open(sys.argv[4],'wb').write(enc(open(sys.argv[2],'rb').read(),Image.open(sys.argv[3])))
