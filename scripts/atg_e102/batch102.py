from seal102 import *
from deploy102 import emit
def prepare(tag,phase,name,blind):
    emit(tag,phase,name,blind)
    log=R/('build'+tag+'.log')
    sync()
    with log.open('wb')as f:subprocess.run(['make','-j'],env=dict(clean(),HHI_JOBS='4'),stdout=f,stderr=f,cwd=W,check=True)
    finish(tag)
if __name__=='__main__':
    for setting in sys.argv[1:]:
        tag,phase,m,b=setting.split('/')
        if not (R/tag/'decoded.csv').exists():prepare(tag,phase,m,bool(int(b)))
