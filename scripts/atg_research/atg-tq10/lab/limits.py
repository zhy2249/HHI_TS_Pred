from validate import *
# Explicit hindsight bounds on the whole tabulated family. No holdout rule is refitted for deployment.
def one(i):
 h,p,o=sheet(i);b=int(points()[i-6]['whole_bits']);prices=100/b
 n=len(h);l=len(P0)+1
 pairs=np.vstack([[0,0,0],P0]);z=np.abs(pairs[:,2]);out0=[];sums=np.zeros((4,2,4,l,3))
 # Individual labels can each choose one plane, constant per intra/inter class.
 for offset in range(0,n,136):
  k=slice(offset,offset+136);raw=exits(h[k],p[k])
  v=raw[:,0].min(1);best=raw[:,0].argmin(1);g=v[:,None,None]-raw
  for t,limit in enumerate([1,2,4,32]):
   use=z<=limit
   up=g[:,use].max(1)
   opt=up.max(1);single=g[:,use].max(-1)
   alt=up.copy();alt[np.arange(len(up)),best]=-1e60
   relax=alt.max(1)
   out0.append(dict(i=i,limit=limit,free=prices*opt.sum(),threshold=prices*np.minimum(opt,1).sum(),retained=prices*np.maximum(opt-1,0).sum(),newLabel=prices*np.maximum(relax,0).sum()))
   for s in range(4):
    x=g[:,:,s]
    others=np.max(np.delete(g[:,0],s,1),1)
    protected=np.maximum(x,others[:,None]);cost=np.maximum(x,0)
    hh=(best==s)
    for j in [0,1]:
     sub=h[k,4]==j
     sums[t,j,s,:,0]+=protected[sub].sum(0)
     sums[t,j,s,:,1]+=cost[sub].sum(0)
     cut=hh&sub
     sums[t,j,s,:,2]+=np.maximum(x[cut],relax[cut,None]).sum(0)
 x=[]
 sums*=prices
 for t,limit in enumerate([1,2,4,32]):
  a=sums[t][:,:,z<=limit]
  base=dict(i=i,limit=limit,**{k:sum(r[k]for r in out0 if r['limit']==limit)for k in ['free','threshold','retained','newLabel']})
  x.append(dict(**base,special=a[:,:,:,0].max((1,2)).sum(),summed=a[:,:,:,1].max(2).sum(),rescue=a[:,:,:,2].max(2).sum(),shared=min(a[:,:,:,1].max(2).sum(),a[:,:,:,2].max(2).sum())))
 np.save(cache/f'lim{i}.npy',sums)
 return x
def joint():
 y=[]
 for g,ii in groups.items():
  m=np.mean([np.load(cache/f'lim{i}.npy')for i in ii],0)
  for t,limit in enumerate([1,2,4,32]):
   use=np.r_[True,abs(P0[:,2])<=limit];a=m[t][:,:,use]
   # for a fixed intra/inter and state, choose min of two valid sum bounds only after summing
   sp=a[:,:,:,0].max((1,2)).sum()
   sm=a[:,:,:,1].max(2).sum()
   res=a[:,:,:,2].max(2).sum()
   tight=np.minimum(a[:,:,:,1].max(2).sum(1),a[:,:,:,2].max(2).sum(1)).sum()
   y.append(dict(scope=g,limit=limit,special=sp,positive=sm,rescue=res,bound=tight))
 save('hindsight',y)
if __name__=='__main__':
 with ProcessPoolExecutor(5)as e:z=sum(e.map(one,range(6,32)),[])
 save('limits',z);joint()
