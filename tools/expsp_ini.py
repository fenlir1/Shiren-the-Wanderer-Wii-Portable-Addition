# Add the PSP extra dungeons (EXPSP1-6) to the Wii dungeon.ini.
# base: work/expsp/dungeon_base.ini (Wii dungeon.ini with the PSP balance changes, no EXPSP)
# out:  work/wii_mod/dungeon.ini
import re,os
import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import W as ROOT
BASE=os.path.join(ROOT,'expsp','dungeon_base.ini'); PSP=os.path.join(ROOT,'jp_x','dungeon.ini'); OUT=os.path.join(ROOT,'wii_mod','dungeon.ini')
def lines(p): return open(p,'rb').read().split(b'\r\n')
W=lines(BASE); P=lines(PSP)
key=lambda l: re.match(rb'^(d|xt|wt|st)(\d+),\s*([^ ,]+)',l)
def psp_rows(sec,name):
    return [l for l in P if (m:=key(l)) and m.group(1)==sec and m.group(3)==name]
out=[]
for l in W:
    m=key(l)
    if not m: out.append(l); continue
    sec,name=m.group(1),m.group(3)
    if sec==b'd':
        if name==b'COMBAT': out+=psp_rows(b'd',b'EXPSP1'); continue
        if name==b'RELEASE2': out.append(l); continue
        if name==b'-':
            for n in range(2,7): out+=psp_rows(b'd',b'EXPSP%d'%n)
            out.append(l); continue
        out.append(l); continue
    if name==b'COMBAT':
        if not any(key(x) and key(x).group(1)==sec and b'EXPSP' in key(x).group(3) for x in out):
            for n in range(1,7):
                rows=psp_rows(sec,b'EXPSP%d'%n)
                if sec==b'wt': rows=[re.sub(rb',water(\s)',rb',water.tex\1',r) for r in rows]
                out+=rows
        continue
    out.append(l)
# renumber each section sequentially
cnt={}
res=[]
for l in out:
    m=key(l)
    if m:
        sec=m.group(1); i=cnt.get(sec,0); cnt[sec]=i+1
        l=b'%s%03d'%(sec,i)+l[len(sec)+len(m.group(2)):]
    res.append(l)
open(OUT,'wb').write(b'\r\n'.join(res))
print({k.decode():v for k,v in cnt.items()})
