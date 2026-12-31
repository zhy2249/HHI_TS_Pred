from common11 import *
import numpy as np
zroot=R/'centreB'
def build():
    zroot.mkdir(exist_ok=True)
    compile_cpp('centre11')
    out=[]
    for x in rows(R/'centresB.csv'):
        k=x['case'];p=R/'momentsB'/k/'moments.bin'
        assert sha(p)==x['sha']
        q=zroot/(k+'.f32')
        vals=subprocess.check_output([R/'centre11',p,q],text=True).strip().split()
        a=dict(zip('blocks nz mismatch sse visible extreme tail'.split(),vals))
        assert 128*int(a['nz'])==q.stat().st_size
        out.append(dict(case=k,scope=x['scope'],sha=sha(q),**a))
    dump(zroot/'audit.csv',out);sync()
    print('valid',len(out),[(k,sum(float(x[k])for x in out))for k in ['blocks','nz','mismatch','sse','visible','extreme']])
def data(scopes):
    keys=[x['case']for x in rows(zroot/'audit.csv')if x['scope']in scopes]
    a=[np.fromfile(zroot/(k+'.f32'),'<f4').reshape(-1,32) for k in keys]
    return np.vstack(a).astype('f8'),keys,np.repeat(np.arange(len(a)),[len(x)for x in a])
if __name__=='__main__':
    for _ in range(150):
        if(R/'centresB.csv').exists():break
        time.sleep(2)
    build()
    for sc in [FITTING,DEV,PRIMARY,CHECK]:
        x,k,ix=data(sc)
        data0=[(j,len(v),round(np.mean(v[:,-2]),4),round(np.std(v[:,-2]),4))for j in range(1,7)for v in [x[x[:,10]==j]]]
        print(sc,data0)

