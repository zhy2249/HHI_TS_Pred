"""Cost of the unchanged four survival paths if their own delayed reconstructions are used."""
from phase import *
def evaluate(i):
 r=[];parameters=np.load(data/'centers.npz')['rules']
 for view in [0] if i<6 else [0,1]:
  b=Batch(i,view);z,m=raw(b,trace=True)
  y=z[:,0,:,0];best=y.min(1);ix=y.argmin(1);idx=np.arange(len(ix))
  a1=e1=None
  if view:a1=load(i,2)[0]
  for name,layer in [('none',0),('prev3',4),('tri',5)]:
   corrected=y.copy();future=y.copy();alt=y.copy()
   for h in range(4):
    valid=y[:,h]<1e32;v=np.where(valid[b.u],m[:,h],abs(b.o))
    assert (v>=0).all()
    u=b.u;j=b.j;p=b.e;d=p-b.l;ob=b.o
    l=np.r_[0,np.cumsum((v%2)*(j%2==0))];e=np.r_[0,np.cumsum((v%2)*(j%2==1))]
    a=(l[p[u]+1]-l[1:])%2;f=(e[p[u]+1]-e[1:])%2
    st=np.where(j%2==0,f+2*a,a+2*f)
    fin=(l[p+1]-l[d])%2+2*((e[p+1]-e[d])%2)
    assert np.all(fin[valid]==h)
    n=np.where(v==0,0,2*v-st%2)
    first=(j==b.l[b.u]);pr=np.where(first,0,np.minimum(3,np.roll(n,-1)))
    after=np.where(j==0,0,np.minimum(3,np.roll(n,1)))
    address=np.maximum(0,np.minimum(7,n-1))+8*(first+2*b.I[u])
    k=np.zeros(len(v),int)if name=='none'else pr if name=='prev3'else (pr+after*4)
    l0=16*address+k
    scale=b.d[u]
    t=parameters[layer,l0];shift=np.sign(t)*np.floor(abs(t)*scale/64+.5)
    orig=center(n,scale)
    moved=np.where((n>0)&(n<=8),np.clip(orig+shift,1,32767),orig)
    price=b.r[b.k+80*st,np.minimum(15,v)]+2*np.log2(np.maximum(v,15)/15.)
    dist=b.w[u]*(abs(b.x)-orig)**2
    vv=np.add.reduceat(price+dist,d)
    assert np.allclose(vv[valid],y[valid,h],atol=1e-7)
    new=np.add.reduceat(price+b.w[u]*(abs(b.x)-moved)**2,d)
    corrected[valid,h]=new[valid]
    if view:
     Y=np.sign(b.x)*orig;Z=np.sign(b.x)*moved
     fut=np.add.reduceat(price+b.w[u]*(a1-Z)**2,d);fut0=np.add.reduceat(price+b.w[u]*(a1-Y)**2,d)
     future[valid,h]=fut[valid];alt[valid,h]=fut0[valid]
   change=corrected.argmin(1);gain=best-corrected[idx,change]
   r.append(dict(i=i,view=view,name=name,changed=int(np.sum(change!=ix)),n=len(ix),net=pct(i,gain.sum()),fixed=pct(i,(best-corrected[idx,ix]).sum()),post=pct(i,(alt[idx,ix]-future[idx,change]).sum())if view else '',first=pct(i,gain[b.p==0].sum())))
 return r
if __name__=='__main__':
 with ProcessPoolExecutor(3)as e:d=list(e.map(evaluate,range(32)))
 write('reprice',sum(d,[]))
