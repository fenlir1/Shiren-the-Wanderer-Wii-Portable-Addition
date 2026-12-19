import sys,os,struct; sys.path.insert(0,os.path.dirname(__file__)); import fsb,merge
def S(name): return (8,b'\xf4'+name+b'\x00')
def I(v): return (8,b'\xf0'+struct.pack('<i',int(v*1024)))
def assign(name,v): return [(0x33,b'\x01\x00'),S(name),I(v),(0x1a,b''),(0x1f,b'')]
def call(fn,*args): return [(0x33,b'\x01\x00'),(8,b'\xf1'+fn),(0x1b,b'')]+list(args)+[(0x1c,b''),(0x1f,b'')]
def inject(path,funcname,stmts,out):
    d,sub,funcs,t=merge.toks(path)
    cos=sorted(co for nm,co in funcs if (funcname in nm)); pos=0x20; groups=[]; pend=list(cos)
    for op,p in t:
        g=[(op,p)]
        if pend and pos>=pend[0] and op==0x1d: g=g+stmts; pend.pop(0)
        groups.append(g); pos+=len(merge.ser1(op,p))
    open(out,'wb').write(merge.build_groups(d,sub,funcs,t,groups))
def warp(flag,mapn,ent=b'dummy',arg=0,extra=()):
    st=[]
    for n,v in extra: st+=assign(n,v)
    for n,v in [(b'$ScenarioFlag',flag),(b'$Dw_ASKA',1),(b'$Dw_ASKA_D',1),(b'$Dw_SENSEI',1),(b'$Dw_SENSEI_D',1),(b'$Dw_SHIREN',1),(b'$Dw_SHIREN_D',1)]: st+=assign(n,v)
    return st+call(b'GotoNextMap',S(b'@'+mapn),I(arg),S(b'~'+ent))
def multi(path,plan,out):
    d,sub,funcs,t=merge.toks(path); fco=dict(funcs)
    targets={fco[k]:v for k,v in plan.items()}
    pos=0x20; groups=[]; cur=None
    for op,p in t:
        g=[(op,p)]
        if pos in targets: cur=targets[pos]
        if cur is not None and op==0x1d: g=g+cur; cur=None
        groups.append(g); pos+=len(merge.ser1(op,p))
    open(out,'wb').write(merge.build_groups(d,sub,funcs,t,groups))
if __name__=='__main__':
    fl,mp=os.environ['WARP'].split(':')
    plan={b'____@TOWN_PL_OOTSUTSUKIMURA.MapIn':warp(float(fl),mp.encode(),os.environ.get('ENT','dummy').encode(),float(os.environ.get('ARG','0')),[(('$'+a).encode(),float(b)) for a,b in (x.split('=') for x in os.environ.get('SET','').split(',') if x)])}
    src=os.environ.get('SRC','merged'); out=sys.argv[1]
    os.makedirs(os.path.dirname(out) or ".",exist_ok=True)
    multi(src+'/script/to001.fsb',plan,out)
