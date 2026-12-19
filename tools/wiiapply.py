# Apply the Riivolution blobs to a copy of the extracted Wii disc (never touches the original).
import os,sys,re,shutil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import WII_DISC as SRC, OUT as PATCH
DST=sys.argv[1] if len(sys.argv)>1 else os.path.join(PATCH,'extracted')
if not os.path.exists(DST): shutil.copytree(SRC,DST)
else:
    shutil.copy2(os.path.join(SRC,'DATA','files','body.dat'),os.path.join(DST,'DATA','files','body.dat'))
import subprocess
subprocess.check_call([sys.executable,os.path.join(os.path.dirname(__file__),'dolpatch.py'),os.path.join(SRC,'DATA','sys','main.dol'),os.path.join(DST,'DATA','sys','main.dol')])
xml=open(os.path.join(PATCH,'riivolution','shiren3psp.xml')).read()
body=os.path.join(DST,'DATA','files','body.dat')
with open(body,'r+b') as f:
    for ext,off in re.findall(r'external="([^"]+)" offset="0x([0-9A-F]+)"',xml):
        d=open(os.path.join(PATCH,'shiren3psp',ext),'rb').read(); f.seek(int(off,16)); f.write(d); print('patched',ext,off)
for disc,ext in re.findall(r'<file disc="(/[^"]+)" external="([^"]+)"/>',xml):
    shutil.copyfile(os.path.join(PATCH,'shiren3psp',ext),os.path.join(DST,'DATA','files',disc.lstrip('/'))); print('replaced',disc)
