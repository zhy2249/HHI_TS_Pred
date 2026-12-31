from limits import *
def data_row(i):
 h,p,o=sheet(i);b=int(points()[i-6]['whole_bits'])
 n=len(h);l=len(P0)+1;pars=[(0,0),(0,1),(.25,1),(.5,1),(1,1),(.1,0),(.25,0),(.5,0),(1,0)]
 sums=np.zeros((len(pars),2,l,4));cover=np.zeros((len(pars),2))
 for offset in range(0,n,192):
  k=slice(offset,offset+192);raw=exits(h[k],p[k]);v=raw[:,0].min(1);best=raw[:,0].argmin(1);g=v[:,None,None]-raw
  alt=g.max(1);alt[np.arange(len(v)),best]=-1e60;safe=np.clip(alt.max(1),-100.,0)
  gap=np.partition(raw[:,0],1,axis=1)[:,1]-v
  for j,(a,d)in enumerate(pars):
   lb=np.clip(-gap*a,-100,0)
   if d:lb=np.minimum(lb,safe)
   for group in (0,1):
    ix=h[k,4]==group;cover[j,group]+=lb[ix].sum()
    sums[j,group]+=np.maximum(g[ix]-lb[ix,None,None],0).sum(0)
 np.savez(cache/f'dual{i}.npz',v=sums*100/b,k=cover*100/b,params=pars)
def summary_dual():
 z=[]
 for g,ii in groups.items():
  t=[np.load(cache/f'dual{i}.npz')for i in ii];A=np.mean([q['v']for q in t],0);C=np.mean([q['k']for q in t],0)
  totals=A.max(2).sum(2)+C
  for j,(a,d)in enumerate(t[0]['params']):
   z.append(dict(scope=g,fraction=a,safe=d,inter=totals[j,0],intra=totals[j,1],sum=totals[j].sum(),best=totals.min(0).sum()))
  print(g,totals.min(0).sum())
 save('dual',z)
if __name__=='__main__':
 with ProcessPoolExecutor(5)as ex:list(ex.map(data_row,range(6,32)))
 summary_dual()
