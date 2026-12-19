# Wii fsb scripts have a big-endian SIR0 header/subheader; convert to the PSP (LE) layout and back.
import struct
def swap(d):
    d=bytearray(d); sub,pl=struct.unpack('>II',d[4:12])
    struct.pack_into('<II',d,4,sub,pl)
    for q in range(sub,pl,4):
        w=d[q:q+4]
        if w!=b'\xaa'*4: d[q:q+4]=w[::-1]
    return d
def unswap(d):
    d=bytearray(d); sub,pl=struct.unpack('<II',d[4:12])
    struct.pack_into('>II',d,4,sub,pl)
    for q in range(sub,pl,4):
        w=d[q:q+4]
        if w!=b'\xaa'*4: d[q:q+4]=w[::-1]
    return d
