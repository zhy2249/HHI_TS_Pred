from common11 import *
import numpy as np
out=R/'gram';out.mkdir(exist_ok=True)
F=20
def capture():
    compile_cpp('project11')
    meta=[]
    for s in rows(R/'planes.csv'):
        k=s['case'];src=R/'complete'/k/'moments.bin'
        assert sha(src)==s['sha']
        dst=out/(k+'.f64')
        vals=subprocess.check_output([R/'project11',src,dst],text=True).strip().split()
        assert dst.stat().st_size==8*24*(F*F+F+2)
        meta.append(dict(case=k,scope=s['scope'],**dict(zip(['blocks','samples','sse','dct_sse','max'],vals))))
    dump(out/'units.csv',meta);sync()
def solve():
    a=rows(out/'units.csv')
    v=np.stack([np.fromfile(out/(s['case']+'.f64'),'<f8').reshape(3,2,4,-1)for s in a])
    assert len(a)==69 and np.all(v[...,1:].sum(axis=(1,2,3,4))!=0)
    w=np.array([float(x['sse'])for x in a])
    xx=v[...,2+F:].reshape(-1,3,2,4,F,F)/w[:,None,None,None,None,None]
    xx+=np.swapaxes(np.tril(xx,k=-1),-1,-2)
    xy=v[...,2:2+F]/w[:,None,None,None,None]
    train=[i for i,x in enumerate(a)if x['scope']in FITTING]
    assert len(train)==21
    xt=xx[train].mean(axis=0);yt=xy[train].mean(axis=0)
    table=[];co=[]
    for m,cols in [('grid',[17]),('counts',[17,18,19]),('adjacent',list(range(5,11))),('correlation',list(range(11,17))),('clamp',[0,1,2]),('spatial',list(range(5))),('all',list(range(F)))]:
        b=np.zeros((3,2,4,F))
        for i,j,k in np.ndindex((3,2,4)):
            p=xt[i,j,k][np.ix_(cols,cols)]
            x=np.linalg.solve(p+np.eye(len(cols))*.0005,yt[i,j,k,cols]);b[i,j,k,cols]=x
            co.append(dict(method=m,density=i,intra=j,alphabet=k,**{f'f{h}':t for h,t in enumerate(b[i,j,k])}))
        gain=(b*xy).sum(axis=-1)*2-np.einsum('abci,xabcij,abcj->xabc',b,xx,b)
        gain=gain.sum(axis=(1,2))*100
        for i,y in enumerate(a):table.append(dict(scope=y['scope'],case=y['case'],method=m,zeros=gain[i,0],nonzeros=sum(gain[i,1:]),joint=sum(gain[i])))
        print(m,[np.round(gain[[i for i,x in enumerate(a)if x['scope']in scopes]].mean(0),4).tolist()for scopes in [FITTING,DEV,PRIMARY,CHECK]],flush=True)
    dump(out/'scores.csv',table);dump(out/'coef.csv',co);sync()
if __name__=='__main__':capture();solve()
