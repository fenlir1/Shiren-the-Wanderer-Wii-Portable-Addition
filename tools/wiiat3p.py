import struct,sys,mmap,os
def special(idx,low,variant):
    if idx==0:
        b=(low<<4)|low; return [b,b]
    if idx==5:
        n=[low]+[(low-1)&15]*3; return [(n[0]<<4)|n[1],(n[2]<<4)|n[3]]
    if idx==1 and variant==0:  # PX rule: [low, low+1, low+1, low+1]
        n=[low]+[(low+1)&15]*3; return [(n[0]<<4)|n[1],(n[2]<<4)|n[3]]
    n=[low]*4
    if idx<=4:
        if variant==0: n[idx-1]=(low-1)&15
        else:
            n=[(low+1)&15]*4; n[idx-1]=low  # alt
    else:
        if variant==0: n[idx-5]=(low+1)&15
        else:
            n=[(low-1)&15]*4; n[idx-5]=low
    return [(n[0]<<4)|n[1],(n[2]<<4)|n[3]]
def dec(buf,variant=0):
    t=buf[4]
    size=buf[5]|(buf[6]<<8)
    if t==ord('N'): return bytes(buf[16:16+size])
    flags=list(buf[7:16]); p=16; end=size; out=bytearray()
    while p<end:
        c=buf[p]; p+=1
        for bit in range(7,-1,-1):
            if p>=end: break
            if c>>bit&1: out.append(buf[p]); p+=1
            else:
                b=buf[p]; p+=1; hi=b>>4; lo=b&15
                if hi in flags: out+=bytes(special(flags.index(hi),lo,variant))
                else:
                    off=((lo<<8)|buf[p])-0x1000; p+=1
                    s=len(out)+off
                    for k in range(hi+3): out.append(out[s+k])
    return bytes(out)
def entries(dirp):
    d=open(dirp,'rb').read(); r=[]
    for i in range(1,len(d)//32):
        e=d[i*32:i*32+32]; nm=e[:28].split(b'\0')[0].decode('latin1')
        v=struct.unpack('>I',e[28:])[0]
        if nm: r.append((nm,v))
    return r
if __name__=='__main__':
    base,outd,variant=sys.argv[1],sys.argv[2],int(sys.argv[3]); pats=sys.argv[4:]
    f=open(base+'/body.dat','rb'); m=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
    for nm,v in entries(base+'/direntry.dat'):
        if not any(nm.endswith(p) or nm==p for p in pats): continue
        if m[v:v+4]!=b'AT3P': print(nm,'no AT3P',m[v:v+8]); continue
        data=b''; p=v; nch=0
        while m[p:p+4]==b'AT3P':
            sz=m[p+5]|(m[p+6]<<8)
            ch=dec(m[p:p+16+sz],variant); data+=ch; nch+=1
            if len(ch)<32000: break
            if m[p+4]==ord('N'):
                p = p+16+sz if m[p+16+sz:p+20+sz]==b'AT3P' else p+sz
            else: p+=sz
        open(os.path.join(outd,nm),'wb').write(data); print(nm,nch,len(data))

# ---- compressor (backrefs + literals only; flag nibbles 7..15 are reserved and never emitted)
FLAGS=bytes([7,8,9,10,11,12,13,14,15])
def comp_chunk(data):
    out=bytearray(); i=0; n=len(data); idx={}
    def add(pos):
        if pos+3<=n: idx.setdefault(data[pos:pos+3],[]).append(pos)
    while i<n:
        ctrl_pos=len(out); out.append(0); ctrl=0
        for bit in range(7,-1,-1):
            if i>=n: break
            best=0; bo=0
            for c in reversed(idx.get(data[i:i+3],[])):
                if i-c>4096: break
                L=0
                while L<9 and i+L<n and data[c+L]==data[i+L]: L+=1
                if L>best: best,bo=L,i-c
                if best==9: break
            if best>=3:
                v=0x1000-bo
                out.append(((best-3)<<4)|(v>>8)); out.append(v&0xff)
                for k in range(best): add(i+k)
                i+=best
            else:
                ctrl|=1<<bit; out.append(data[i]); add(i); i+=1
        out[ctrl_pos]=ctrl
    sz=16+len(out)
    assert sz<0x10000
    return b'AT3P'+b'X'+bytes([sz&0xff,sz>>8])+FLAGS+bytes(out)
def compress(data):
    assert len(data)%32000!=0, 'size multiple of 32000'
    return b''.join(comp_chunk(data[i:i+32000]) for i in range(0,len(data),32000))+b'AT3PE'+b'\0'*11
def decompress_stream(buf):
    data=b''; p=0
    while buf[p:p+4]==b'AT3P':
        sz=buf[p+5]|(buf[p+6]<<8)
        if buf[p+4]==ord('N'): ch=bytes(buf[p+16:p+16+sz]); p+=16+sz
        else: ch=dec(buf[p:p+sz]); p+=sz
        data+=ch
        if len(ch)<32000: break
    return data,p
