from pool13 import *
dtype=np.dtype([('id','i4'),('t','i4'),('n','f8'),('g','f4',48),('h','f4',1176)])
assert dtype.itemsize==4912
ii,jj=np.tril_indices(48)
def read_ids(part):
 for r in tab13('probe_'+part):
  i=r['i'];A=np.fromfile(work13/f'{i}.id',dtype=dtype)
  assert A['n'].sum()==int(r['n'])and len(set(A['id']))==len(A)
  h=np.zeros((len(A),48,48));h[:,ii,jj]=A['h'];h[:,jj,ii]=A['h']
  yield i,A,h
def construct():
 M=1362;g=np.zeros((M,D));h=np.zeros((M,D,D));task=np.full(M,-1,int);n=np.zeros(M)
 for i,A,H in read_ids('train'):
  u=A['id'];old=task[u];assert np.all((old==-1)|(old==A['t']))
  g[u]+=A['g'];h[u]+=H;n[u]+=A['n'];task[u]=A['t']
 print('observed',int((n>0).sum()),'n>1e4',int((n>1e4).sum()),'n>1e5',int((n>1e5).sum()),flush=True)
 with (work13/'idstats.npz').open('wb')as f:np.savez_compressed(f,g=g,H=h,n=n,task=task);f.flush();os.fsync(f.fileno())
 return g,h,n,task
def solveid(g,h,n,task,desc,B):
 specs=[];local=[];G=[]
 choices=[3,5,9,13,17,25]
 for k in choices:
  idx=np.array(dictionary()[desc[k]['name']]);v=B[k,task].copy();v[task<0]=0
  m=h[:,idx[:,None],idx];dg=g[:,idx]-np.einsum('ijk,ik->ij',m,v[:,idx])
  for d in (0,16,64,256,1024):
   b=v.copy()
   if d:
    diff=dg.copy();D0=np.diagonal(m,axis1=1,axis2=2)
    H=m+np.eye(len(idx))*(d+.12*D0)[:,None,:]
    b[:,idx]+=np.linalg.solve(H,diff[:,:,None])[:,:,0]
   specs.append(dict(id=len(specs),family=k,prior=d,scheme='fit'))
   local.append(b);G.append(B[k])
  a=np.einsum('ij,ij->i',v,g);c=np.einsum('ij,ijk,ik->i',v,h,v)
  for d in (4,16,64):
   mult=np.clip((a+d)/(c+d),-1.,3.)
   specs.append(dict(id=len(specs),family=k,prior=d,scheme='scale'));local.append(mult[:,None]*v);G.append(B[k])
 return specs,np.stack(local),np.stack(G)
def predictors():
 p=np.load(work13/'pool.npz');spec,B=build(p['g'],p['H'])
 g,h,n,t=construct();names,W,V=solveid(g,h,n,t,spec,B)
 pts=[];costs=np.zeros((len(names),2,2,1362))
 for i,a,H in read_ids('select'):
  u=a['id'];b=co[i];weight=100/(math.log(2)*int(b['bits']));active=t[u]>=0
  assert np.all((t[u]==-1)|(t[u]==a['t']))
  y=W[:,u].copy();y[:,~active]=V[:,a['t'][~active]]
  signal=np.einsum('kjl,jl->kj',y,a['g'])*weight
  energy=np.einsum('kjl,jlm,kjm->kj',y,H,y)*weight
  for k,v in enumerate(names):
   aa=signal[k].sum();d=energy[k].sum();pts.append(dict(i=i,cfg=b['cfg'],seq=b['seq'],qp=b['qp'],**v,signal=aa,cost=d,gain=aa-.5*d))
 out=report(pts,['signal','cost','gain'],list(names[0]))
 save13('private',out);save13('private_points',pts)
 for k,x in by(out,lambda r:r['family']).items():
  for c in ['LB','RA']:
   rows=sorted((z for z in x if z['cfg']==c),key=lambda r:-r['gain']);v=rows[0]
   orig=next(z for z in x if z['cfg']==c and z['prior']==0)
   print(k,c,round(orig['gain'],6),v['scheme'],v['prior'],round(v['gain'],6))
if __name__=='__main__':predictors()

