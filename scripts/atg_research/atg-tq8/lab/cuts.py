from records import *
def anchors(k):
 d=Q/'anchors'/k
 p=d/'region.bin';assert sha(p)==js(d/'receipt.json')['sha']
 a=np.fromfile(p,'<i4');i=0;rec=[]
 while i<len(a):
    h=a[i:i+16];i+=16;n=h[3]*h[4];x=a[i:i+7*n].reshape(n,7);i+=n*7
    assert np.array_equal(np.sort(x[:,6]),np.arange(n))
    rec.append((h,x))
 assert i==len(a) and len(rec)==js(d/'receipt.json')['blocks']
 return rec
def missing(k):
 src=Q/('m1'if prefix(k)=='core'else'validation')/k;B=bits(k)
 assert sha(src/'paths.csv')==js(src/'receipt.json')['table']
 z,ix,cost,j,w,e,a,poc,kn=paths(k)
 reps=read(Q/'materials/detail'/k/'audit.csv');v=np.array([int(t['visit'])for t in reps])
 ids=np.loadtxt(src/'paths.csv',delimiter=',',skiprows=1,usecols=(0,1,2,3,15,16,17,18,19,20,23,24),dtype='i8')
 rows=np.isin(ids[:,0],v);r=ids[rows]
 assert np.array_equal(r[:,0],v[e])and np.array_equal(r[:,1],a[e]) and np.array_equal(r[:,[2,3,4,5,6,7,10,11]],z[:,[0,1,5,6,7,8,10,11]])
 ar=anchors(k);index=np.zeros((len(ar),1024),np.int32)
 for idx,(h,x) in enumerate(ar):index[idx,:len(x)]=x[x[:,6],3]
 assert np.array_equal(kn,np.count_nonzero(index[a],1))
 m,t,st,delta,pri,L,K,dnz,ham=z[:,:9].T;orgend=t[(m==1)&(ham==0)]
 base=mn(np.where(m<=2,j,np.inf),ix)
 # Certified pair relative to Current: two Hamming changes and two support flips; same K.
 lo=r[:,8];hi=r[:,9];d=hi-lo
 I=(m<=3)&(dnz==2)&(ham==2)&(K==kn[e])&(t==orgend[e])
 assert ((d[I]>0)&(lo[I]>=0)).all()
 l=abs(index[a[e],lo]);u=abs(index[a[e],hi]);assert np.all((l[I]==0)^(u[I]==0))
 F=I&(((l+u)&1)==1)
 assert np.all(d[F]%2==0)
 # Determine movement cost relative to Current within this two-word subproblem. Cancellation with other alternatives excluded by taking a lower envelope.
 stats=[]
 for tag,g in [('all',F),('mask0011',F&(d%4==2)),('blind4',F&(d%4==0)),('only2',F&(d==2)),('unit2',F&(d==2)&(l+u==1)),('unit2_inner',F&(d==2)&(l+u==1)&(lo>0)&(hi<z[ix,5][e])),('mask00001111',F&(((lo//4)^(hi//4))%2==1))]:
    p=mn(np.where(g,j,np.inf),ix);b=j[ix];adv=np.maximum(base-p,0)
    stats.append(dict(case=k,tag=tag,rows=int(g.sum()),any_tu=w@np.isfinite(p),near01=w@(p<=b+.1),near1=w@(p<=b+1),extra=100*(w@adv)/B,share_CD=(w@adv)/(w@(base-mn(np.where(m<=3,j,np.inf),ix))),overOriginal=100*(w@np.maximum(b-p,0))/B,positive=w@(base>p+1.e-7),tu=w.sum(),first=100*(w@(adv*(poc==0)))/B))
 # 8-tap periodic parity readout. Fix first two by quotienting constant direction within each parity.
 scores=[]
 for i in range(64):
    mask=i<<2;g=F&(((mask>>(lo.clip(0)%8))^(mask>>(hi.clip(0)%8)))%2==1)
    p=mn(np.where(g,j,np.inf),ix)
    scores.append(dict(case=k,mask='m'+format(mask,'08b')[::-1],available=w@np.isfinite(p)/w.sum(),cheap=w@(p<=j[ix]+.25)/w.sum(),extra=100*w@np.maximum(base-p,0)/B))
 print(k,len(r),stats[0]['rows'],round(stats[0]['extra'],5),flush=True)
 return stats,scores
if __name__=='__main__':
 from concurrent.futures import ProcessPoolExecutor
 with ProcessPoolExecutor(3)as pool:parts=list(pool.map(missing,main()))
 write('mask_checks',sum([x[0]for x in parts],[]));write('masks',sum([x[1]for x in parts],[]))
