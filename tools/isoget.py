import pycdlib, sys, os
iso=pycdlib.PyCdlib(); iso.open(sys.argv[1])
out=sys.argv[2]; os.makedirs(out,exist_ok=True)
for p in sys.argv[3:]:
    with open(os.path.join(out,os.path.basename(p)),'wb') as f:
        iso.get_file_from_iso_fp(f, iso_path='/'+p.lstrip('/'))
