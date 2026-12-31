from stats11 import *
L=56;times=[8,64,512,4096,32768]
def fitrows(i):
 d=np.fromfile(work11/(i+'.fit'),dtype='f8').reshape(5,49,2+L+L*L)
 U=d[:,:,L:-2].reshape(5,49,L,L)
 H=U+np.tril(U,-1).swapaxes(-1,-2)
 return d[:,:,:L],H,d[:,:,-2]
def loadfit(part):
 items=tab11('packets_'+part);n=0.;values=[]
 for q in items:
  i=q['i'];g,h,c=fitrows(i)
  assert np.all(c.sum(-1)==int(q['n'])) and np.isfinite(h).all() and np.allclose(h,h.swapaxes(-1,-2))
  yield i,g,h
def solve(h,g,lam=.06):
 d=np.diagonal(h,axis1=-2,axis2=-1)
 a=h+np.eye(h.shape[-1])*(lam*d+np.mean(d,axis=-1,keepdims=True)*.00001+1.e-4)[...,None,:]
 return np.linalg.solve(a,g[...,None])[...,0]
def design():
 G=np.zeros((5,49,L));H=np.zeros((5,49,L,L))
 for i,g,h in loadfit('train'):G+=g;H+=h
 w=[]
 for key,sl in [('scalar',np.arange(8)),('joint',np.arange(8,24)),('read',np.arange(24,40)),('product',np.arange(40,56)),('all',np.arange(56)),('small',np.arange(24))]:
  a=H[:,:,sl[:,None],sl[None,:]];b=G[:,:,sl]
  for reg in ((.06,.5,2.)if key in ('small','all')else (.06,)):
   X=np.zeros_like(G);X[:,:,sl]=solve(a,b,reg);w.append((key,reg,X))
 return w
def run():
 spec=design();W0=np.array([x[-1]for x in spec]);out=[]; bytask=[]
 for i,g,h in loadfit('select'):
  z=co[i];M=100./(int(z['bits'])*np.log(2))
  a=np.einsum('hijk,ijk->hij',W0,g)*M
  b=np.einsum('hijk,ijkl,hijl->hij',W0,h,W0)*M
  for n,(k,l,_)in enumerate(spec):
   for j,t in enumerate(times):
    signal=a[n,j].sum();cost=b[n,j].sum()
    out.append(dict(i=i,seq=z['seq'],cfg=z['cfg'],qp=z['qp'],key=k,lam=l,time=t,signal=signal,cost=cost,gain=signal-.5*cost,half=.5*signal-.125*cost))
    if k=='all'and l==.06:
     for tag in range(49):bytask.append(dict(i=i,task=tag,time=t,signal=a[n,j,tag],cost=b[n,j,tag]))
 save11('predict_points',out);save11('predict_detail',bytask)
 s=report(out,['signal','cost','gain','half'],['key','lam','time'])
 save11('predict_score',s)
 save11('predict_clips',report(out,['signal','cost','gain','half'],['key','lam','time','seq']))
 for cfg in ['LB','RA']:
  for r in sorted([r for r in s if r['cfg']==cfg],key=lambda x:-x['gain'])[:7]:print(cfg,r['key'],r['time'],r['lam'],*(round(r[k],4)for k in ('signal','cost','gain','half')))
if __name__=='__main__':run()
