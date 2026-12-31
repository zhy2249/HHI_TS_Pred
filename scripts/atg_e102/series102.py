from seal102 import *
from deploy102 import emit
def prepare(tag,phase,name,blind):
    emit(tag,phase,name,blind)
    log=R/('build'+tag+'.log')
    sync()
    with log.open('wb')as f:subprocess.run(['make','-j'],env=dict(clean(),HHI_JOBS='4'),stdout=f,stderr=f,cwd=W,check=True)
    finish(tag)
def series():
    for i in range(200):
        if (R/'P1/decoded.csv').is_file():break
        time.sleep(3)
    assert (R/'P1/decoded.csv').is_file()
    for tag,phase,m,blind in [('P2','Plan','front',1),('P3','Plan','micro',1),('P4','Plan','gate',1)]:
        if not (R/tag/'decoded.csv').is_file():prepare(tag,phase,m,bool(blind))
if __name__=='__main__':series()
