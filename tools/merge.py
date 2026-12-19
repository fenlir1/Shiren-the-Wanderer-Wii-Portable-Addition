import sys,os,difflib,struct; sys.path.insert(0,os.path.dirname(__file__)); import fsb
def ser1(op,p):
    o=bytes([op])+p
    k=fsb.OPS[op]
    if k=='s' or (k=='v' and p[0]!=0xf0): o+=b'\0'
    return o
def key(tok):
    op,p=tok
    if op==0x34: return 'T'
    if op==0x33: return 'L'
    return bytes([op])+p
def toks(path):
    d,sub,funcs=fsb.load(path)
    return d,sub,funcs,fsb.parse(d,0x20,fsb.code_end(d,sub,funcs),fsb.OPS)
def merge(jp,en,log):
    dj,subj,fj,tj=toks(jp); de,sube,fe,te=toks(en)
    kj=[key(t) for t in tj]; ke=[key(t) for t in te]
    sm=difflib.SequenceMatcher(None,kj,ke,autojunk=False)
    out=list(tj); stats=dict(match=0,paired=0,jponly=0,enonly=0)
    for tag,i1,i2,j1,j2 in sm.get_opcodes():
        if tag=='equal':
            for a,b in zip(range(i1,i2),range(j1,j2)):
                if tj[a][0]==0x34: out[a]=te[b]; stats['match']+=1
        else:
            JA=[a for a in range(i1,i2) if tj[a][0]==0x34]; EB=[b for b in range(j1,j2) if te[b][0]==0x34]
            n=min(len(JA),len(EB))
            for a,b in zip(JA,EB): out[a]=te[b]; stats['paired']+=1
            if len(JA)>n:
                stats['jponly']+=len(JA)-n
                for a in JA[n:]: log.append(('JPONLY',os.path.basename(jp),tj[a][1].decode('cp932','replace')))
            if len(EB)>n:
                stats['enonly']+=len(EB)-n
                for b in EB[n:]: log.append(('ENONLY',os.path.basename(jp),te[b][1].decode('latin1')))
    return dj,subj,fj,tj,out,stats
def build(dj,subj,fj,tj,out):
    # rebuild code, remap function offsets
    code=bytearray(); newpos={}; p=0x20
    for i,(old,new) in enumerate(zip(tj,out)):
        newpos[p]=0x20+len(code); p+=len(ser1(*old)); code+=ser1(*new)
    newpos[p]=0x20+len(code); newpos[0]=0
    endj=fsb.code_end(dj,subj,fj)
    body=bytearray(dj[:0x20])+code
    # copy the tail (padding+names+subheader+ptrlist) while relocating
    tail=dj[endj:]; shift=len(body)-endj
    # align shift to 4 by padding with 0xaa like original
    pad=(-shift)%16; body+=b'\xaa'*pad; shift+=pad
    body+=tail
    d=bytearray(body)
    # header ptrs
    sub,pl=struct.unpack('<II',dj[4:12]); struct.pack_into('<II',d,4,sub+shift,pl+shift)
    ns=sub+shift
    # subheader first 3 words: two ptrs (to ?), and 0x20
    a,b,c=struct.unpack('<III',dj[sub:sub+12])
    def fix(x): return x+shift if x>=endj else newpos[x]
    struct.pack_into('<III',d,ns,fix(a),fix(b),c)
    q=12
    while True:
        np_,co=struct.unpack('<II',dj[sub+q:sub+q+8])
        if np_==0 or np_>=len(dj): break
        struct.pack_into('<II',d,ns+q,np_+shift,newpos[co]); q+=8
    return bytes(d)
def dec_ptrs(d,pl):
    pos=0; out=[]; p=pl; acc=0
    while True:
        b=d[p]; p+=1
        acc=(acc<<7)|(b&0x7f)
        if b&0x80: continue
        if acc==0: break
        pos+=acc; out.append(pos); acc=0
    return out,p
def enc_ptrs(ps):
    o=bytearray(); prev=0
    for x in ps:
        v=x-prev; prev=x; chunk=[v&0x7f]; v>>=7
        while v: chunk.append((v&0x7f)|0x80); v>>=7
        o+=bytes(reversed(chunk))
    return bytes(o)+b'\0'
def build2(dj,subj,fj,tj,out):
    d=bytearray(build(dj,subj,fj,tj,out))
    sub,pl=struct.unpack('<II',dj[4:12]); endj=fsb.code_end(dj,subj,fj)
    shift=struct.unpack('<I',d[4:8])[0]-sub
    ps,pend=dec_ptrs(dj,pl)
    ps=[x+shift if x>=endj else x for x in ps]
    newpl=pl+shift
    enc=enc_ptrs(ps)
    oldlen=pend-pl
    trailer=dj[pend:]
    d=d[:newpl]+enc+trailer
    return bytes(d)
def units(t):
    # collapse runs of text (0x34 with interleaved 0x33) into one unit: (key, [token idx])
    u=[]; i=0; n=len(t)
    while i<n:
        if t[i][0]==0x34:
            j=i; last=i
            while j<n and t[j][0] in (0x34,0x33):
                if t[j][0]==0x34: last=j
                j+=1
            u.append(('MSG',list(range(i,last+1)))); i=last+1
        else:
            u.append((key(t[i]),[i])); i+=1
    return u
def merge_u(jp,en,log):
    dj,subj,fj,tj=toks(jp); de,sube,fe,te=toks(en)
    uj=units(tj); ue=units(te)
    sm=difflib.SequenceMatcher(None,[k for k,_ in uj],[k for k,_ in ue],autojunk=False)
    repl={}  # first JP idx -> list of EN tokens ; other JP idxs in run -> delete
    st=dict(match=0,paired=0,jponly=0,enonly=0)
    def put(a,b):
        ia=uj[a][1]; ib=ue[b][1]
        repl[ia[0]]=[te[k] for k in ib]
        for k in ia[1:]: repl[k]=[]
    for tag,i1,i2,j1,j2 in sm.get_opcodes():
        if tag=='equal':
            for a,b in zip(range(i1,i2),range(j1,j2)):
                if uj[a][0]=='MSG': put(a,b); st['match']+=1
        else:
            A=[a for a in range(i1,i2) if uj[a][0]=='MSG']; B=[b for b in range(j1,j2) if ue[b][0]=='MSG']
            for a,b in zip(A,B): put(a,b); st['paired']+=1
            for a in A[len(B):]:
                st['jponly']+=1; log.append(('JPONLY',os.path.basename(jp),' | '.join(tj[k][1].decode('cp932','replace') for k in uj[a][1] if tj[k][0]==0x34)))
            for b in B[len(A):]:
                st['enonly']+=1; log.append(('ENONLY',os.path.basename(jp),' | '.join(te[k][1].decode('latin1') for k in ue[b][1] if te[k][0]==0x34)))
    return dj,subj,fj,tj,repl,st
def build_repl(dj,subj,fj,tj,repl):
    # expand into new token list and old->new position mapping by building with groups
    groups=[]
    for i,t in enumerate(tj):
        groups.append(repl.get(i,[t]))
    return build_groups(dj,subj,fj,tj,groups)
def build_groups(dj,subj,fj,tj,groups):
    code=bytearray(); newpos={0:0}; p=0x20
    for old,g in zip(tj,groups):
        newpos[p]=0x20+len(code); p+=len(ser1(*old))
        for t in g: code+=ser1(*t)
    newpos[p]=0x20+len(code)
    endj=fsb.code_end(dj,subj,fj)
    body=bytearray(dj[:0x20])+code
    tail=dj[endj:]; shift=len(body)-endj
    pad=(-shift)%16; body+=b'\xaa'*pad; shift+=pad
    d=bytearray(body+tail)
    sub,pl=struct.unpack('<II',dj[4:12]); struct.pack_into('<II',d,4,sub+shift,pl+shift)
    ns=sub+shift
    a,b,c=struct.unpack('<III',dj[sub:sub+12])
    fx=lambda x: x+shift if x>=endj else newpos[x]
    struct.pack_into('<III',d,ns,fx(a),fx(b),c)
    q=12
    while True:
        np_,co=struct.unpack('<II',dj[sub+q:sub+q+8])
        if np_==0 or np_>=len(dj): break
        struct.pack_into('<II',d,ns+q,np_+shift,newpos[co]); q+=8
    ps,pend=dec_ptrs(dj,pl)
    ps=[x+shift if x>=endj else x for x in ps]
    return bytes(d[:pl+shift]+enc_ptrs(ps)+dj[pend:])
