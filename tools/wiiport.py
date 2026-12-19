# Port PSP balance data into US Wii ini tables (line-level replacement of chosen keys).
import re,os,sys
import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import W as ROOT
WII=os.path.join(ROOT,'wii_x'); PSP=os.path.join(ROOT,'jp_x'); OUT=os.path.join(ROOT,'wii_mod')
BOSSES=['mon%03d'%i for i in list(range(440,447))+list(range(449,452))+list(range(454,457))+[459,462,463]+list(range(469,481))]
PORT={
 'monster.ini': ['mon004','mon247']+BOSSES,
 'param.ini':   ['Etc.GitanMamuruPrice','Etc.BillGatesPrice','TurnCount.Powerup','TurnCount.Defenceup'],
 'dungeon.ini': ['d029'],
 'item.ini':    ['item612','item260','item262','item263'],
}
def keyof(ln):
    s=ln.lstrip()
    if s.startswith(('//','#')): return None
    m=re.match(r'([A-Za-z0-9_.]+)\s*[,=]',s)
    return m.group(1) if m else None
def port(name,keys):
    w=open(os.path.join(WII,name),'rb').read().split(b'\r\n')
    p=open(os.path.join(PSP,name),'rb').read().split(b'\r\n')
    pmap={}
    for ln in p:
        k=keyof(ln.decode('cp932','replace'))
        if k and k not in pmap: pmap[k]=ln
    done=set()
    for i,ln in enumerate(w):
        k=keyof(ln.decode('cp932','replace'))
        if k in keys and k not in done:
            if w[i]!=pmap[k]: print(name,'changed',k)
            w[i]=pmap[k]; done.add(k)
    miss=set(keys)-done
    assert not miss,(name,miss)
    data=b'\r\n'.join(w)
    open(os.path.join(OUT,name),'wb').write(data)
if __name__=='__main__':
    for n,k in PORT.items(): port(n,k)
