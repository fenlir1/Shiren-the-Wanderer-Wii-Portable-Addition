# Blank Wii-style banner background (the grey swoosh with no text) used for the six PSP-only
# dungeon banners. Swoosh = union of the swoosh-coloured pixels of several Wii banners (the text
# hides a different part in each), with the Wii drop shadow redrawn. Writes work/expsp/banner/bg.png.
import os,sys,mmap
import numpy as np
from PIL import Image,ImageFilter
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import wiiat3p as A, bannertex as B
from paths import W,WII_DIR
OUT=os.path.join(W,'expsp','banner')
def load(ks):
    e=A.entries(os.path.join(WII_DIR,'direntry.dat')); ent={}
    for n,v in e: ent.setdefault(n,v)
    f=open(os.path.join(WII_DIR,'body.dat'),'rb'); m=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
    offs=sorted(set(ent.values())); r={}
    for k in ks:
        v=ent['banner_%02d.tex'%k]; slot=offs[offs.index(v)+1]-v; r[k]=A.decompress_stream(m[v:v+slot])[0]
    return r
def main():
    os.makedirs(OUT,exist_ok=True)
    src=load([53,79,91,92,93,94,95,96,97,98,99])
    arr=np.stack([np.array(B.dec(d)) for d in src.values()]).astype(np.int16)
    SW=np.array([156,156,139])
    near=(np.abs(arr[...,:3]-SW).sum(-1)<40)&(arr[...,3]>200)
    mask=near.any(0)[:128]
    for x in range(512):   # fill vertical gaps per column (text antialias inside the band)
        ys=np.nonzero(mask[:,x])[0]
        if len(ys): mask[ys.min():ys.max()+1,x]=True
    m=Image.fromarray((mask*255).astype(np.uint8))
    m=m.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    edge=m.filter(ImageFilter.GaussianBlur(0.7))
    top=Image.new('RGBA',(512,128),(0,0,0,0))
    shadow=Image.new('RGBA',(512,128),(30,30,30,0)); shadow.putalpha(edge.point(lambda v:v*0.45))
    shadow=shadow.transform((512,128),Image.AFFINE,(1,0,-1,0,1,-4)).filter(ImageFilter.GaussianBlur(2))
    top.alpha_composite(shadow)
    sw=Image.new('RGBA',(512,128),tuple(SW)+(0,)); sw.putalpha(edge); top.alpha_composite(sw)
    base=np.array(B.dec(src[53]))
    base[:128]=np.array(top)
    Image.fromarray(base).save(os.path.join(OUT,'bg.png'))
if __name__=='__main__': main()
