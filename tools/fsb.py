import struct,sys,os
# token = (op, payload bytes)
FIX={}  # op -> fixed payload len
STR=set()
def parse(d, start, end, ops):
    p=start; out=[]
    while p<end:
        op=d[p]
        if op not in ops: raise ValueError('unknown op %02x at %x: %r'%(op,p,d[p-40:p+40]))
        kind=ops[op]
        if kind=='s':
            e=d.index(0,p+1); out.append((op,d[p+1:e])); p=e+1
        elif kind=='v':  # 08 xx
            t=d[p+1]
            if t==0xf0: out.append((op,d[p+1:p+6])); p+=6
            elif t==0xf4:
                e=d.index(0,p+2); e=d.index(0,e+1); out.append((op,d[p+1:e])); p=e+1
            else:
                e=d.index(0,p+2); out.append((op,d[p+1:e])); p=e+1
        else:
            out.append((op,d[p+1:p+1+kind])); p+=1+kind
    return out
def load(path):
    d=open(path,'rb').read()
    sub,pl=struct.unpack('<II',d[4:12])
    funcs=[]; q=sub+12
    if sub+12>len(d): return d,sub,funcs
    while True:
        np,co=struct.unpack('<II',d[q:q+8])
        if np==0 or np>=len(d): break
        e=d.index(0,np); funcs.append((d[np:e],co)); q+=8
    return d,sub,funcs


def code_end(d,sub,funcs):
    end=min([d.index(f[0]+b'\0') for f in funcs] or [sub])
    while d[end-1]==0xaa: end-=1
    return end

OPS={0x08:'v',0x33:2,0x34:'s',0x36:'s'}
for _o in list(range(0x01,0x24))+[0x30,0x31,0x32,0x35]:
    OPS.setdefault(_o,0)
for _o in range(0x24,0x2e): OPS[_o]=1
