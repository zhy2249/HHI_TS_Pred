"""Decision prices on actual frozen L1 split prefixes. No training or encoder search."""
from common104 import *
import numpy as np
dest=R/'Prefix'
def getdata():
    dest.mkdir(exist_ok=True)
    for link,target in [(R/'quad/Prefix',dest),(dest/'wide',R/'Axis/wide')]:
        if not link.exists():link.symlink_to(target,target_is_directory=True)
    write(dest/'order.txt','wide 4\n');compile_cpp('prefixcost')
    subprocess.run([R/'prefixcost',R/'quad',','.join(PRIMARY),'Prefix'],env=dict(clean(),OMP_NUM_THREADS='1'),check=True)
    sync()
def price(r,q):
    lp=1+(r*np.minimum(q,511-q))//512
    z=np.where(q<256,r-lp,lp)
    nxt=np.where(q<256,lp<<np.minimum(6,8-np.floor(np.log2(lp)).astype('i')), (r-lp)*(1+((r-lp)<256).astype('i')))
    assert (nxt>=64).all()and(nxt<=510).all()
    return np.log2(r/z),np.log2(r/(r-z)),nxt
def solve():
    term=(W/'source/Lib/CommonLib/Contexts.cpp').read_text().split('m_binFracBits[512] = {')[1].split('};')[0]
    frac=np.array([[int(x),int(y)] for x,y in re.findall(r'\{\s*\{\s*(\d+),\s*(\d+)\s*\}\s*\}',term)])/32768
    assert frac.shape==(512,2)
    rows0=[];totals=[]
    for sc,k,n,p in sources(PRIMARY):
        rec=np.fromfile(dest/'priced'/k/'prefix.u16','<u2').reshape(-1,5).astype('i')
        assert len(rec)and rec[:,3].max()<n
        rows0.append(rec)
    values=np.concatenate(rows0)
    pair,which=np.unique(values[:,0]*512+values[:,1],return_inverse=True)
    print('distinct pairs',len(pair),'events',len(values),flush=True)
    def costs(r,u,v):
        a,b,j=price(r,u);c,d,_=price(j,v)
        return np.stack([a,b+c,b+d],axis=-1)
    def nominal(u,v):
        return np.stack([frac[u,0],frac[u,1]+frac[v,0],frac[u,1]+frac[v,1]],axis=-1)
    r=np.arange(64,511,dtype='i')[None,:]
    chunks=[]
    for start in range(0,len(pair),512):
        a=pair[start:start+512]
        z=costs(r,(a//512)[:,None],(a%512)[:,None])
        H=np.max(z[:,:,:,None]-z[:,:,None,:],axis=1)
        l=np.max(H+H.transpose(0,2,1),axis=(1,2))/2
        c=(H[:,0,1]+H[:,1,2]+H[:,2,0])/3
        d=(H[:,0,2]+H[:,2,1]+H[:,1,0])/3
        eps=np.maximum(l,np.maximum(c,d))
        assert np.all(eps<=4*l/3+1e-10)
        # Paths with 0, 1 or 2 edges suffice after subtracting the maximal cycle mean.
        h=H-eps[:,None,None]
        label=np.zeros((len(a),3))
        for i in range(2):label=np.maximum(label,np.max(h+label[:,None,:],axis=2))
        base=nominal(a//512,a%512)
        risk=lambda b:np.max(H-b[:,:,None]+b[:,None,:],axis=(1,2))
        assert np.max(np.abs(risk(label)-eps))<1e-10
        quant=np.rint(label*32768)/32768
        assert np.all(risk(quant)<=eps+1/32768+1e-10)
        chunks.append(np.column_stack([l,eps,risk(base),risk(quant),quant]))
    result=np.concatenate(chunks)
    t=0
    for j,rec in enumerate(rows0):
        k=list(sources(PRIMARY))[j][1]
        b=result[which[t:t+len(rec)]];t+=len(rec)
        u,v,r0=rec[:,:3].T
        actual=costs(r0,u,v)
        before=np.ptp(actual-nominal(u,v),axis=1)
        after=np.ptp(actual-b[:,4:],axis=1)
        assert (before<=b[:,2]+1e-10).all() and (after<=b[:,3]+1e-10).all()
        totals.append(dict(case=k,count=len(rec),lo=int(r0.min()),hi=int(r0.max()),triple=int((b[:,1]>b[:,0]+1e-10).sum()),
                       pair_bound=float(b[:,0].mean()),cycle_bound=float(b[:,1].mean()),old_worst=float(b[:,2].mean()),new_worst=float(b[:,3].mean()),
                       mean_old=float(before.mean()),mean_new=float(after.mean()),tail_old=float(np.quantile(before,.95)),tail_new=float(np.quantile(after,.95))))
    dump(dest/'decisions.csv',totals)
    summary=dict(distinct=len(pair),events=len(values),three=sum(x['triple']for x in totals))
    for e in ['pair_bound','cycle_bound','old_worst','new_worst','mean_old','mean_new']:
        summary[e]=sum(x['count']*x[e]for x in totals)/len(values)
    write(dest/'result.json',json.dumps(summary,indent=1));sync();print(summary)
if __name__=='__main__':
    os.nice(12)
    getdata();solve()
