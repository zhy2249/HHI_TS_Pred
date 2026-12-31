from stable import *
from aggregate import label
import shutil,hashlib
allkeys=dev+test+paths
def catalog():
 rows=[]
 for k in allkeys:
    d=here/'capture'/k;m=load(d/'record.json')
    assert m['r'] and int(m['n'])==int(m['md5'])
    dct=dat(k,'cover')
    rows.append(dict(**label(k),configuration='RA_HIGH'if k.startswith('RA_')else'LB_HIGH',stream=m['p'],raw=m['raw'],configuration_sha=m['conf'],decoder=m['decoder'],output=m['r'],md5=m['md5'],tu_digest=m['tu'],cost_digest=m['sign'],units=len(dct),purpose='diagnostic only',bd_rate='NA'))
 assert sum(d['md5']for d in rows)==115
 write('catalog.csv',rows)
def stable_study():
 out=[];fn=[];pack={}
 for k in allkeys:
    z=csvread(here/'capture'/k/'stable.csv')
    s=100/label(k)['bits']
    for ctrl in ['real','mirror']:
        r=[v for v in z if v['control']==ctrl and v['mode']=='last'and float(v['tau'])==1.]
        if not len(r):print('empty',k,ctrl);continue
        c=np.array([[float(v[f])for f in ['stay','turn','poc','num','odims','area' if 'area'in v else 'w','h','o','best']]for v in r])
        pack[k+'_'+ctrl]=c
        a,b,poc=c[:,:3].T
        value=np.maximum(a,b);assert np.max(np.abs(value-[float(v['net'])for v in r]))<1e-8
        score=lambda delta:np.maximum(a,b-delta).sum()
        lo=0.;hi=max(0.,max(b-a)+1)
        if score(0)>0:
            for _ in range(50):
                mid=(lo+hi)/2
                if score(mid)>0:lo=mid
                else:hi=mid
        count=len(value)
        impacts=np.bincount(poc.astype(int),value,minlength=label(k)['frames'])[1:]
        rows=dict(**label(k),control=ctrl,units=count,turned=int((b>a).sum()),gain_bits=score(0),value=s*score(0),surcharge_limit=lo,first16=s*impacts[:16].sum(),later=s*impacts[16:].sum(),winner_pocs=int(np.count_nonzero(impacts>1e-7)),loser_pocs=int(np.count_nonzero(impacts< -1e-7)),max_frame=s*max(impacts),net_omit_best_contribution=s*(score(0)-max(impacts)))
        out.append(rows)
        if ctrl=='real': print(k,' '.join(f'{q}={rows[q]:.6g}'for q in ['units','turned','value','surcharge_limit','winner_pocs','loser_pocs','net_omit_best_contribution']))
        for j,u in enumerate(c):fn.append(dict(clip=k,control=ctrl,stay=u[0],turn=u[1],poc=int(u[2]),tu=int(u[3]),dct2=int(u[4]),width=int(u[5]),height=int(u[6]),base_class=int(u[7]),selected_class=int(u[8])))
 write('audit.csv',out);write('unit_costs.csv',fn)
def witnesses():
 result=[]
 for k in paths:
    ids=[int(v['num'])for v in csvread('examples.csv')if v['title']==label(k)['title']and int(v['frames'])==label(k)['frames']]
    for n,(q,b,pos,cost)in enumerate(blocks(k)):
        if n not in ids:continue
        w,h=q[3:5];N=w*h;W=math.sqrt(lam0(q));to=lambda x:x.reshape(h,w).astype(float)
        typ=kind(q);a,basis=mat(w,typ[0]),mat(h,typ[1])
        trans=lambda v:(basis@v@a.T).ravel()
        idx=scan(h,w);qq=b[:,3]
        p=to(b[:,1]);x=trans((to(b[:,0])-p)/W)
        g=pc(p)/W;u=trans(g-g.mean());u[0]=0
        u/=np.linalg.norm(u)
        i,c,si,t,sg=sweep(u)
        v=dict(key=k,tu=n,qp=q[5],w=w,h=h,lam=W**2,types=list(typ),x=x.tolist(),u=u.tolist(),scan=idx.tolist(),nz=[int(x)for x in np.where(qq)[0]])
        result.append(v)
 assert len(result)==6
 save(here/'witness.json',result)
if __name__=='__main__':
 if 'short'in sys.argv:
    with cf.ProcessPoolExecutor(3)as p:list(p.map(two,dev+test))
 catalog();stable_study();witnesses()
