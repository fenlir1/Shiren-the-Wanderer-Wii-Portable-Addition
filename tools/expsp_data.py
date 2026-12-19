# Build the EXPSP (PSP extra dungeons) data files for the Wii from the original Wii copies in work/expsp/.
#   text.ini        + PlaceName.EXPSP1-6
#   script_map.ini  + @DUNGEON_EXPSPn.MapIn/MapStart/MapOut=rd_other.fsb
#   rd_other.fsb    as on PSP: EXPSPn.MapIn = Portal lighting (DOKODEMO.MapIn), MapStart = empty (DOKODEMO.MapStart),
#                   MapOut = GotoNextMap(@WORLDMAP_JUMP), injected into the unused, empty COMBAT.MapOut.
#                   MapOut is what runs when the dungeon ends (cleared, quit or fainted).
#                   Note: inject.multi/fsb.load name functions one entry shifted, so "COMBAT.MapStart" there
#                   is the code the engine runs for COMBAT.MapOut (fsbreal.py shows the real table).
import os,sys; sys.path.insert(0,os.path.dirname(__file__)); import wiifsb,inject,fsbadd
from paths import W as ROOT; E=os.path.join(ROOT,'expsp'); M=os.path.join(ROOT,'wii_mod')
NAMES=['Kokoha Shiren','Kokodemo Shiren','Sokoha Asuka','Sokodemo Asuka','Mukouha Sensei','Mukoudemo Sensei']
# text.ini
t=open(os.path.join(E,'text.ini'),'rb').read()
anchor=b'PlaceName.RELEASE2 =Mysterious Dungeon\r\n'; assert t.count(anchor)==1
add=b''.join(b'PlaceName.EXPSP%d =%s\r\n'%(i+1,n.encode()) for i,n in enumerate(NAMES))
open(os.path.join(M,'text.ini'),'wb').write(t.replace(anchor,anchor+add))
# script_map.ini
s=open(os.path.join(E,'script_map.ini'),'rb').read()
anchor=b'@DUNGEON_COMBAT.MapOut=rd_other.fsb\r\n'; assert s.count(anchor)==1
add=b''.join(b'@DUNGEON_EXPSP%d.%s=rd_other.fsb\r\n'%(i,k) for i in range(1,7) for k in (b'MapIn',b'MapStart',b'MapOut'))
open(os.path.join(M,'script_map.ini'),'wb').write(s.replace(anchor,anchor+add))
# rd_other.fsb
le=os.path.join(E,'rd_other_le.fsb'); tmp=le+'.tmp'
open(le,'wb').write(wiifsb.swap(open(os.path.join(E,'rd_other.fsb'),'rb').read()))
inject.multi(le,{b'____@DUNGEON_COMBAT.MapStart':inject.call(b'GotoNextMap',inject.S(b'@WORLDMAP_JUMP'))},tmp)
d=open(tmp,'rb').read(); os.remove(tmp)
al=[]
for i in range(1,7):
    al+=[(b'____@DUNGEON_EXPSP%d.MapIn'%i,b'____@DUNGEON_DOKODEMO.MapIn'),
         (b'____@DUNGEON_EXPSP%d.MapStart'%i,b'____@DUNGEON_DOKODEMO.MapStart'),
         (b'____@DUNGEON_EXPSP%d.MapOut'%i,b'____@DUNGEON_COMBAT.MapOut')]
d=fsbadd.add(d,al)
open(os.path.join(E,'rd_other_new_le.fsb'),'wb').write(d)
open(os.path.join(M,'rd_other.fsb'),'wb').write(wiifsb.unswap(d))
print('ok')
