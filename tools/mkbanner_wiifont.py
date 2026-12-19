# Banners for the six PSP-only dungeons in the US Wii banner font: letters are cut from real Wii
# banners (white text coverage), set with the Wii spacing, centred, and get the Wii-style shadow on
# the swoosh. Writes work/pspban/banner_100..105.png (Wii 512x256 layout; pspbanner.py scales them).
import os,sys
import numpy as np
from PIL import Image,ImageFilter
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import W
OUT=os.path.join(W,'pspban')
Y0,Y1=40,126
NAMES={100:'Kokoha Shiren',101:'Kokodemo Shiren',102:'Sokoha Asuka',103:'Sokodemo Asuka',104:'Mukouha Sensei',105:'Mukoudemo Sensei'}
# source banners, in order of preference (the first ones are not squeezed)
SOURCES=[(0,'Karakuri Pass'),(4,'Sanuki Forest'),(24,'Bedrock Area'),(16,'Tsukiyomi Shrine'),(18,'Karakuri Mansion'),(28,'Mountain of Water')]

_WII={}
def coverage(n):
    if not _WII:
        sys.path.insert(0,os.path.dirname(__file__)); import pspbanner; _WII.update(pspbanner.wii_banners())
    a=np.array(_WII['%02d'%n].convert('RGBA')).astype(float)
    lum=a[...,:3].mean(-1); return (a[...,3]/255)*np.clip((lum-160)/90,0,1)

def runs(cov):
    col=(cov[Y0:Y1]>0.3).any(0); r=[];s=None
    for x,c in enumerate(list(col)+[False]):
        if c and s is None: s=x
        if not c and s is not None: r.append((s,x)); s=None
    return r

def glyphs():
    ref={}; out={}
    for n,name in SOURCES:
        cov=coverage(n); r=runs(cov); chars=name.replace(' ','')
        assert len(r)==len(chars),(n,len(r))
        widths={c:(b-a) for c,(a,b) in zip(chars,r)}
        if not ref: ref=widths; sq=1.0
        else:
            common=[c for c in widths if c in ref and c not in 'iI']
            sq=float(np.median([widths[c]/ref[c] for c in common]))
        for c,(a,b) in zip(chars,r):
            if c in out: continue
            g=cov[Y0:Y1,max(0,a-2):b+2]
            im=Image.fromarray((g*255).astype(np.uint8))
            if abs(sq-1)>0.02: im=im.resize((max(1,round(im.width/sq)),im.height),Image.LANCZOS)
            out[c]=im
    return out

def text_mask(name,G,gap=-1,space=21):
    parts=[];w=0
    for c in name:
        if c==' ': w+=space; parts.append(None); continue
        parts.append((w,G[c])); w+=G[c].width+gap
    m=Image.new('L',(w,Y1-Y0),0)
    for p in parts:
        if p: m.paste(Image.fromarray(np.maximum(np.array(m.crop((p[0],0,p[0]+p[1].width,Y1-Y0))),np.array(p[1]))),(p[0],0))
    if m.width>440: m=m.resize((440,m.height),Image.LANCZOS)   # the Wii squeezes long names the same way
    return m

def main():
    os.makedirs(OUT,exist_ok=True); G=glyphs()
    if not os.path.exists(os.path.join(W,'expsp','banner','bg.png')):
        import bannerbg; bannerbg.main()
    bg=np.array(Image.open(os.path.join(W,'expsp','banner','bg.png')).convert('RGBA')).astype(float)
    for k,name in NAMES.items():
        m=text_mask(name,G); full=Image.new('L',(512,256),0); x=256-m.width//2; full.paste(m,(x,Y0))
        t=np.array(full).astype(float)/255
        sh=np.array(full.transform(full.size,Image.AFFINE,(1,0,-2,0,1,-4)).filter(ImageFilter.GaussianBlur(1.5))).astype(float)/255
        img=bg.copy()
        img[...,:3]*=(1-0.75*sh)[...,None]          # shadow falls on the swoosh only
        a=img[...,3]/255; na=t+a*(1-t)
        rgb=(255*t[...,None]+img[...,:3]*(a*(1-t))[...,None])/np.maximum(na,1e-6)[...,None]
        img=np.dstack([rgb,na*255]).clip(0,255).astype(np.uint8)
        Image.fromarray(img).save(os.path.join(OUT,'banner_%d.png'%k))
    print('ok',sorted(G))
if __name__=='__main__': main()
