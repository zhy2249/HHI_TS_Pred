from seal102 import *
from deploy_compact import emit,common,dest,put
def recoverbase():
    for path in (common/'Contexts.h',dest/'Observation.h'):
        dst=W/path
        ref=R/'versions/K0/HHI'/path
        if sha(dst)==sha(ref):continue
        assert sha(dst)==sha(R/'versions/K1/HHI'/path)
        put(path,ref.read_text())
def manufacture(tag,phase,m,blind):
    if (R/tag/'decoded.csv').exists():return
    recoverbase()
    emit(tag,phase,m,blind)
    log=R/('build'+tag+'.log')
    with log.open('wb')as f:subprocess.run(['make','-j'],cwd=W,stdout=f,stderr=f,check=True,env=dict(clean(),HHI_JOBS='5'))
    finish(tag)
if __name__=='__main__':
    for arg in sys.argv[1:]:
        tag,grp,n,hi=arg.split('/')
        manufacture(tag,grp,n,int(hi))

