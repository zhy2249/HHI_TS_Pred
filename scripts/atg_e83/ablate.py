"""Match group sets and round counts before taking the four conditional contrasts."""
from plan import make
from pathlib import Path
import sys,shutil
r=Path(sys.argv[1]);g=[0,1,2,6,9,10,13,14,15,16]
for name in ['refit','noX','noW']:
    shutil.copyfile(r/'refit'/f'{name}.tbl',r/f'{name}.tbl')
    make(r,'cut'+name,[(name,g)])
for name in ['contact','node','cal']:
    make(r,'cut'+name,[(name,g)])
assert (r/'cutrefit.tbl').read_bytes()==(r/'plainwide.tbl').read_bytes()
print('frozen model identical')
