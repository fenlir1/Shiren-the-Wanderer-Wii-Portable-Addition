# Add function-table aliases to an fsb (LE layout): new names that point at the code of existing functions.
#   python fsbadd.py info file.fsb
import sys,os,struct; sys.path.insert(0,os.path.dirname(__file__)); import merge
def table(d):
    sub,pl=struct.unpack('<II',d[4:12]); funcs=[]; q=sub+12
    while True:
        np_,co=struct.unpack('<II',d[q:q+8])
        if np_==0 or np_>=len(d): break
        e=d.index(0,np_); funcs.append((d[np_:e],co,np_)); q+=8
    return sub,pl,funcs,q
def info(d):
    sub,pl,funcs,term=table(d); ps,pend=merge.dec_ptrs(d,pl)
    print('len',hex(len(d)),'sub',hex(sub),'pl',hex(pl),'funcs',len(funcs),'term',hex(term),'ptrs',len(ps))
    return funcs
def real_table(d):
    """The engine's function table: (code offset, name pointer) pairs from sub+8, ended by (0,0).
    (table() above reads it one entry shifted: each name gets the NEXT function's offset.)"""
    sub,pl=struct.unpack('<II',d[4:12]); funcs=[]; q=sub+8
    while True:
        co,np_=struct.unpack('<II',d[q:q+8])
        if np_==0: break
        funcs.append((d[np_:d.index(0,np_)],co,np_)); q+=8
    return sub,pl,funcs,q
def add(d,aliases):
    """aliases: list of (newname, existing name). Returns new LE fsb bytes.
    Each new name runs exactly the code the engine runs for the existing name."""
    d=bytes(d); sub,pl,funcs,term=real_table(d)
    co_of={n:co for n,co,_ in funcs}
    ps,pend=merge.dec_ptrs(d,pl)
    blob=bytearray(); newpos=[]
    for n,_ in aliases: newpos.append(sub+len(blob)); blob+=n+b'\0'
    blob+=b'\xaa'*((-len(blob))%4)
    ins=len(blob); nsub=sub+ins
    a,b=struct.unpack('<II',d[sub:sub+8])
    fx=lambda x: x+ins if x>=sub else x
    sh=bytearray(struct.pack('<II',fx(a),fx(b)))
    for n,co,np_ in funcs: sh+=struct.pack('<II',co,fx(np_))
    for i,(n,old) in enumerate(aliases): sh+=struct.pack('<II',co_of[old],newpos[i])
    sh+=b'\0'*8
    body=bytearray(d[:sub])+blob+sh
    body+=b'\xaa'*((-len(body))%16)
    npl=len(body)
    nps=[(x+ins if x>=sub else x) for x in ps]
    e0=nsub+8+8*len(funcs)
    for i in range(len(aliases)): nps+=[e0+8*i,e0+8*i+4]
    nps=sorted(set(nps))
    out=body+merge.enc_ptrs(nps)+d[pend:]
    struct.pack_into('<II',out,4,nsub,npl)
    return bytes(out)
if __name__=='__main__':
    if sys.argv[1]=='info': info(open(sys.argv[2],'rb').read())
