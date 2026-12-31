"""Optimistic diagonal product calculation using the archived decision prices."""
from records import *
def run(k):
 z,ix,m,j,w,e,a,poc,kn=paths(k)
 mode,term,st,delt,priority,L,K,dnz,ham=z[:,:9].T;term=term.copy();term[ix]=term[(mode==1)&(ham==0)]
 B=bits(k);rows=[];n=a.max()+1
 q=first(np.where(mode<=3,j,np.inf),ix,e)
 # weights used per TU; form disjoint batches in record ID order within picture.
 frame=np.full(n,-1);frame[a]=poc;assert np.all(frame[a]==poc)
 for typ,h in [('K',K%2),('KL',(K^L)%2),('k2',K//2%2),('T',term%2)]:
    for lock in [0,1]:
        ok=(mode<=3)&(h!=h[q][e])
        if lock:ok&=term==term[q][e]
        alt=mn(np.where(ok,j,np.inf),ix)-j[q]
        low=np.full(n,np.inf);hi=np.zeros(n);np.minimum.at(low,a,alt);np.maximum.at(hi,a,alt)
        for l in [1,2,4,8,16,32,64,128]:
            # Short final groups are retained and still charged a bit of hypothetical demand
            costs=[]
            for b in np.unique(frame):
                x=frame==b;g=np.arange(0,x.sum(),l)
                costs.append(np.stack([mn(v[x],g) for v in (low,hi)],axis=1))
            f=np.vstack(costs)
            upper=np.maximum(0,1-f[:,0]/2);lower=np.maximum(0,1-f[:,1]/2)
            rows.append(dict(k=k,read=typ,lock=lock,length=l,groups=len(f),envelope100=100*len(f)/B,available=np.mean(f[:,0]<np.inf),affordable=np.mean(f[:,0]<2),net_if_free_switch=100*upper.sum()/B,conservative=100*lower.sum()/B,coverage=100*np.sum(f[:,0]<=.25)/B,perfect_bound=100*len(f)/B))
 return rows
if __name__=='__main__':
 rows=sum([run(k)for k in main()],[]);write('pooling',rows)
 for r in ['K','k2','T']:
    for lock in [1,0]:
        z=[]
        for k in [1,2,4,8,16,32,64,128]:
            v=[q for q in rows if q['read']==r and q['lock']==lock and q['length']==k]
            z.append([np.mean([x[t]for x in v[:4]])for t in ['affordable','net_if_free_switch','conservative']])
        print(r,lock,np.round(z,4).T)
