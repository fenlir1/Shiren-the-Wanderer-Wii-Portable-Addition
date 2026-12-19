# Disassemble Wii main.dol by virtual address: python ppcdis.py START END
import capstone,sys,struct
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from paths import DOL
D=open(DOL,'rb').read()
O=struct.unpack('>18I',D[0:72]);A=struct.unpack('>18I',D[72:144]);S=struct.unpack('>18I',D[144:216])
def off(v):
    for i in range(18):
        if S[i] and A[i]<=v<A[i]+S[i]: return O[i]+v-A[i]
md=capstone.Cs(capstone.CS_ARCH_PPC,capstone.CS_MODE_32|capstone.CS_MODE_BIG_ENDIAN); md.skipdata=True
def dis(a,b):
    o=off(a); return [(i.address,i.mnemonic,i.op_str) for i in md.disasm(D[o:o+b-a],a)]
if __name__=='__main__':
    for x in dis(int(sys.argv[1],16),int(sys.argv[2],16)): print('%08x  %s %s'%x)
