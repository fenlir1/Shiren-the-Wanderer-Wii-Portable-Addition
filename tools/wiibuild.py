# Build Riivolution patch: compress modified Wii files into AT3P and write in place into /body.dat slots.
import os,sys,mmap
sys.path.insert(0,os.path.dirname(__file__)); import wiiat3p as W
from paths import W as ROOT, WII_DIR, OUT as _OUT
BODY=os.path.join(WII_DIR,'body.dat'); DIRE=os.path.join(WII_DIR,'direntry.dat')
MOD=os.path.join(ROOT,'wii_mod'); OUT=sys.argv[1] if len(sys.argv)>1 else _OUT
def main():
    e=W.entries(DIRE); offs=sorted(set(v for n,v in e)); ent={}
    for n,v in e: ent.setdefault(n,v)
    f=open(BODY,'rb'); m=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
    rd=os.path.join(OUT,'shiren3psp'); os.makedirs(rd,exist_ok=True)
    patches=[]
    for n in sorted(os.listdir(MOD)):
        v=ent[n]; slot=offs[offs.index(v)+1]-v
        _,oldlen=W.decompress_stream(m[v:v+slot])
        data=open(os.path.join(MOD,n),'rb').read()
        blob=W.compress(data)
        if len(blob)<oldlen+16: blob+=b'\xdd'*(oldlen+16-len(blob))
        assert len(blob)<=slot,(n,hex(len(blob)),hex(slot))
        assert W.decompress_stream(blob)[0]==data
        ext=n.replace('.','_')+'.bin'; open(os.path.join(rd,ext),'wb').write(blob)
        patches.append((ext,v)); print(n,hex(v),hex(len(blob)),'slot',hex(slot))
    # New files (PSP extra dungeon banners): placed in the unused tail of other banner slots, added to direntry.dat
    import struct as _st
    extras=[('banner_%d.tex'%k,os.path.join(ROOT,'expsp','banner','banner_%d.tex'%k)) for k in range(100,106)]
    hosts=['banner_%02d.tex'%k for k in range(92,98)]
    newent=[]
    for (n,p),h in zip(extras,hosts):
        assert h not in os.listdir(MOD)
        v=ent[h]; slot=offs[offs.index(v)+1]-v
        _,used=W.decompress_stream(m[v:v+slot])
        blob=W.compress(open(p,'rb').read()); assert W.decompress_stream(blob)[0]==open(p,'rb').read()
        at=v+((used+0x7ff)&~0x7ff); assert at-v+len(blob)<=slot,(n,hex(used),hex(len(blob)))
        ext=n.replace('.','_')+'.bin'; open(os.path.join(rd,ext),'wb').write(blob)
        patches.append((ext,at)); newent.append((n.encode(),at)); print('new',n,hex(at),hex(len(blob)))
    dd=bytearray(open(DIRE,'rb').read()); cnt=_st.unpack('>I',dd[:4])[0]
    rows=[bytes(dd[32*i:32*i+32]) for i in range(1,cnt+1)]
    for n,at in newent: rows.append(n.ljust(28,b'\0')+_st.pack('>I',at))
    rows.sort(key=lambda r:r[:28].split(b'\0')[0]); assert 32*(len(rows)+1)<=len(dd)
    for i,r in enumerate(rows): dd[32*(i+1):32*(i+2)]=r
    _st.pack_into('>I',dd,0,len(rows))
    open(os.path.join(rd,'direntry.dat'),'wb').write(dd)
    xml=['<wiidisc version="1">','\t<id game="RFSE"/>','\t<options>','\t\t<section name="Shiren the Wanderer (Wii) Portable Addition">',
         '\t\t\t<option name="PSP changes" default="1">','\t\t\t\t<choice name="Enabled"><patch id="shiren3psp"/></choice>','\t\t\t</option>',
         '\t\t</section>','\t</options>','\t<patch id="shiren3psp" root="/shiren3psp">']
    for ext,v in patches: xml.append('\t\t<file disc="/body.dat" external="%s" offset="0x%X"/>'%(ext,v))
    xml.append('\t\t<file disc="/direntry.dat" external="direntry.dat"/>')
    # Keep this mod's save apart from the retail game's NAND save (first launch copies the existing save).
    xml.append('\t\t<savegame external="/riivolution/save/shiren3psp" clone="true"/>')
    # PSP extra dungeons: code + relocated map table (see expsp_code.py)
    import expsp_code
    eblob,ehooks,_=expsp_code.build()
    xml.append('\t\t<memory offset="0x%08X" value="%s"/>'%(expsp_code.BASE,eblob.hex().upper()))
    for a,v,o in ehooks: xml.append('\t\t<memory offset="0x%08X" value="%s" original="%s"/>'%(a,v.hex().upper(),o.hex().upper()))
    # In-game Fast Mode (replaces the "Pick-up Animation" option, label in text.ini; see wiifastmode.py)
    import wiifastmode
    fblob,fhooks=wiifastmode.build()
    xml.append('\t\t<memory offset="0x%08X" value="%s"/>'%(wiifastmode.CAVE,fblob.hex().upper()))
    for a,w in fhooks: xml.append('\t\t<memory offset="0x%08X" value="%s" original="%s"/>'%(a,w.hex().upper(),wiifastmode.originals()[a]))
    xml+=['\t</patch>']
    # PSP attack-animation speed (code patch, see atkspeed.py)
    import atkspeed,struct as _s
    cave,hooks=atkspeed.build()
    xml.append('\t<patch id="atkspeed">')
    xml.append('\t\t<memory offset="0x%08X" value="%s"/>'%(atkspeed.CAVE,cave.hex().upper()))
    orig={0x80101d4c:'7C6E1B78',0x80101f14:'80610250',0x80105eb4:'38001A48'}
    for a,w in hooks: xml.append('\t\t<memory offset="0x%08X" value="%s" original="%s"/>'%(a,w.hex().upper(),orig[a]))
    xml.append('\t</patch>')
    # PSP walking speed (shorter step slide, see walkspeed.py)
    import walkspeed
    xml.append('\t<patch id="walkspeed">')
    for a,w in walkspeed.build(): xml.append('\t\t<memory offset="0x%08X" value="%s" original="%s"/>'%(a,w.hex().upper(),walkspeed.originals()[a]))
    xml+=['\t</patch>','</wiidisc>','']
    i=xml.index('\t\t</section>')
    xml[i:i]=['\t\t\t<option name="PSP attack animation speed" default="1">','\t\t\t\t<choice name="Enabled"><patch id="atkspeed"/></choice>','\t\t\t</option>',
                 '\t\t\t<option name="PSP walking speed" default="1">','\t\t\t\t<choice name="Enabled"><patch id="walkspeed"/></choice>','\t\t\t</option>']
    os.makedirs(os.path.join(OUT,'riivolution'),exist_ok=True)
    open(os.path.join(OUT,'riivolution','shiren3psp.xml'),'w',newline='\n').write('\n'.join(xml))
main()
