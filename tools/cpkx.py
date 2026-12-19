import sys,os,struct
sys.path.insert(0,os.path.dirname(__file__))
from cpk import load, layla_dec
def extract(path,out,filt=None):
    f,cpk,toc=load(path)
    base=cpk['TocOffset'] if cpk['TocOffset']<cpk.get('ContentOffset',0) or True else 0
    for r in toc:
        name=(r['DirName']+'/' if r['DirName'] else '')+r['FileName']
        if filt and not any(x in name for x in filt): continue
        off=r['FileOffset']+(cpk['TocOffset'] if cpk['TocOffset']<cpk['ContentOffset'] else cpk['ContentOffset'])
        f.seek(off); d=f.read(r['FileSize'])
        if d[:8]==b'CRILAYLA': d=layla_dec(d)
        if len(d)!=r['ExtractSize']: print('SIZE MISMATCH',name,len(d),r['ExtractSize'])
        p=os.path.join(out,name); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(d)
if __name__=='__main__': extract(sys.argv[1],sys.argv[2],sys.argv[3:] or None)
