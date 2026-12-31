from testlift import *
def infer(b):
 # conservative outside the sign-prediction region, owner is last nonzero
 if b.i<6:
  m=np.load(data/f'audit{b.i}.npz')['meta'];mask=np.zeros(len(b.l),bool);mask[m[:,0].astype(int)]=m[:,6]
 else:
  t,a=old(b.i)
  if not b.view:t=t[(t[:,[6,7,8]]==0).all(1)]
  assert len(t)==len(b.l)
  # DCT proxy is recorded in different size order; L>=64 guarantees at least 4x4 outside? use actual sizes per order reconstructed separately
  if b.view:
   mask=np.zeros(len(b.l),bool)
   for w,h in np.unique(t[:,1:3],axis=0):
    ix=np.where((t[:,1]==w)&(t[:,2]==h))[0];xy=stencil(w,h)[0][b.l[ix]]
    mask[ix]=(xy[:,0]>=max(4,w//2))|(xy[:,1]>=max(4,h//2))
  else:
   # Position outside every possible area for this L and area (conservative)
   mask=np.ones(len(b.l),bool)
   for w,h in it.product((4,8,16,32),repeat=2):
    ix=np.where(b.n==w*h)[0];xy=stencil(w,h)[0][b.l[ix]];mask[ix]&=(xy[:,0]>=max(4,w//2))|(xy[:,1]>=max(4,h//2))
 return mask
def hcost(z,tag):
 b=np.arange(8);p=np.array([(int(s)&tag).bit_count()%2 for s in b]);a=z[:,:8][:,p==0].min(1);e=z[:,:8][:,p==1].min(1)
 return np.minimum(a,e),a,e
def pilot(i):
 rows=[]
 for view in [0]if i<6 else[0,1]:
  b=Batch(i,view);ref=core(b);r=ref[:,:8].min(1)
  mask=infer(b);target=b.o[b.e]<0
  for g in [0,1,2,3,4,5,7,10,12,13]:
   z=ref if not g else core(b,g)
   assert np.allclose(z[:,:8].min(1),r)
   for tag in ([1,2,3]if not g else [4,5,7]):
    free,y0,y1=hcost(z,tag)
    gap=abs(y1-y0)
    for cut in [0,32,64,128]:
     live=mask&(b.l>=cut);valid=live&(gap<1e30)
     bits0=lambda q:pct(i,np.sum(q))
     rows.append(dict(i=i,view=view,g=g,tag=tag,cut=cut,count=int(live.sum()),eligible=bits0(live),missing=bits0(live&~valid),cost=bits0((np.where(target,y1,y0)-free)[valid]),iid=bits0(gap[valid]/2),relax=bits0(np.maximum(0,1-gap[valid]/2)),dense=bits0(np.maximum(0,1-gap[b.l>=cut]/2))))
 return rows
if __name__=='__main__':
 ii=list(range(4))+ids('learn')
 with ProcessPoolExecutor(4)as ex:ans=list(ex.map(pilot,ii))
 write('parity',sum(ans,[]))
 for view,ls in [(0,ans[:4]),(0,ans[4:]),(1,ans[4:])]:
  for cut in [0,32,64,128]:
   u=[[r for r in t if r['view']==view and r['cut']==cut]for t in ls]
   y=np.mean([[[r[k]for k in ['eligible','missing','cost','iid','relax','dense']] for r in t]for t in u],0)
   j=y[:,3].argmin()
   print(len(ls),view,cut,u[0][j]['g'],u[0][j]['tag'],y[j].round(5))
