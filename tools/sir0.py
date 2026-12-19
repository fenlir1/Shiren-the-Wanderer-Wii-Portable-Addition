import struct
def ptrs(b,be=True):
    E='>' if be else '<'
    root,plist=struct.unpack(E+'II',b[4:12])
    out=[];i=plist;acc=0;cur=0
    while i<len(b):
        c=b[i];i+=1
        cur=(cur<<7)|(c&0x7f)
        if c&0x80: continue
        if cur==0: break
        acc+=cur; out.append(acc); cur=0
    return root,plist,out
