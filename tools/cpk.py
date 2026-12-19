import struct, sys, os
def utf(data):
    assert data[:4]==b'@UTF', data[:4]
    tsize=struct.unpack('>I',data[4:8])[0]; t=data[8:8+tsize]
    rows_off,str_off,data_off,name_off,ncols,rowlen,nrows=struct.unpack('>IIIHHHI',t[0:22][:2]+t[2:22]) if False else (None,)*7
    rows_off=struct.unpack('>H',t[2:4])[0]; str_off,data_off,name_off=struct.unpack('>III',t[4:16])
    ncols,rowlen=struct.unpack('>HH',t[16:20]); nrows=struct.unpack('>I',t[20:24])[0]
    def s(o):
        e=t.index(b'\0',str_off+o); return t[str_off+o:e].decode('cp932','replace')
    cols=[];p=24
    fmt={0:'>B',1:'>b',2:'>H',3:'>h',4:'>I',5:'>i',6:'>Q',7:'>q',8:'>f',0xA:'str',0xB:'data'}
    def rd(typ,p):
        f=fmt[typ]
        if f=='str': return s(struct.unpack('>I',t[p:p+4])[0]),4
        if f=='data':
            o,l=struct.unpack('>II',t[p:p+8]); return (t[data_off+o:data_off+o+l]),8
        n=struct.calcsize(f); return struct.unpack(f,t[p:p+n])[0],n
    for i in range(ncols):
        flags=t[p]; p+=1; nm=s(struct.unpack('>I',t[p:p+4])[0]); p+=4
        st=flags&0xF0; typ=flags&0x0F; const=None
        if st==0x30: const,n=rd(typ,p); p+=n
        cols.append((nm,st,typ,const))
    rows=[]
    for r in range(nrows):
        p=rows_off+r*rowlen; row={}
        for nm,st,typ,const in cols:
            if st==0x50: v,n=rd(typ,p); p+=n; row[nm]=v
            elif st==0x30: row[nm]=const
            else: row[nm]=None
        rows.append(row)
    return rows
def layla_dec(src):
    assert src[:8]==b'CRILAYLA'
    usize,hoff=struct.unpack('<II',src[8:16])
    prefix=src[16+hoff:16+hoff+0x100]
    out=bytearray(usize+0x100)
    # bit reader from end backwards
    pos=len(src)-0x100-1  # hmm compressed data region is src[16:16+hoff]
    data=src[16:16+hoff]
    bitpool=0;bitsleft=0;ip=len(data)-1
    def getbits(n):
        nonlocal bitpool,bitsleft,ip
        v=0
        while n>0:
            if bitsleft==0:
                bitpool=data[ip]; ip-=1; bitsleft=8
            take=min(bitsleft,n)
            v=(v<<take)|((bitpool>>(bitsleft-take))&((1<<take)-1))
            bitsleft-=take; n-=take
        return v
    op=usize+0x100-1; end=0x100
    while op>=end:
        if getbits(1):
            back=getbits(13)+3; ln=3
            vle=[2,3,5,8]; lvl=0
            while True:
                b=getbits(vle[min(lvl,3)]); ln+=b
                if b!=(1<<vle[min(lvl,3)])-1: break
                lvl+=1
            for _ in range(ln):
                out[op]=out[op+back]; op-=1
                if op<end: break
        else:
            out[op]=getbits(8); op-=1
    out[:0x100]=prefix
    return bytes(out)
def load(path):
    f=open(path,'rb'); hdr=f.read(16); f.seek(16); size=struct.unpack('<I',hdr[8:12])[0]
    cpk=utf(f.read(size))[0]
    toc_off=cpk['TocOffset']; f.seek(toc_off+16); f.seek(toc_off); h=f.read(16); sz=struct.unpack('<I',h[8:12])[0]
    toc=utf(f.read(sz))
    return f,cpk,toc
if __name__=='__main__':
    f,cpk,toc=load(sys.argv[1])
    print({k:v for k,v in cpk.items() if not isinstance(v,bytes)})
    for r in toc[:int(sys.argv[2]) if len(sys.argv)>2 else 99999]:
        print(r.get('ID'),r.get('DirName'),r.get('FileName'),r.get('FileOffset'),r.get('FileSize'),r.get('ExtractSize'))
