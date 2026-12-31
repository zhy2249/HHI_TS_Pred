import math
from factor18 import *
from compact15 import discrete
base={'v':'Q16r+V512+L4+M4','i':'Q16r+I256_8+L4+M4','b':'ref'}
def moments(k):
 a=np.fromfile(work18/(k+'.stat'),'<f8').reshape(384,2401)
 n=a[:,0];truth=a[:,1:49];teacher=a[:,49:97]
 h=a[:,97:].reshape(384,48,48)
 assert n.sum()==89401447 and (np.diagonal(h,axis1=1,axis2=2)>=0).all()
 v=tab18(k+'_train')
 assert len(v)==77 and set(x['i']for x in v)=={i for i,r in co.items()if r['part']=='train'}
 assert all((u['i'],u['active'])==(w['i'],w['active'])for u,w in zip(v,tab17('loop_train17')))
 assert all((u['i'],u['teacher'])==(w['i'],w['teacher'])for u,w in zip(v,tab18('v_train')))
 return n,truth,teacher,h+np.tril(h,-1).transpose(0,2,1)
def make(X,B,g,offset,skip=0):
 # penalize distance from existing read pivot, preserving the control slope scale
 # X is an unconstrained target, B is the local metric, g includes the read offset
 now=offset.copy()
 widths=[slice(0,8),slice(8,24)]
 def loss(x):
  return quad(B,x)-2*(g*x).sum(1)
 def project(j,y):
  sl=widths[j];opp=widths[1-j]
  R=B[:,sl,sl];f=g[:,sl]-np.einsum('kij,kj->ki',B[:,sl,opp],y[:,opp])
  t=np.linalg.solve(R,f[:,:,None])[:,:,0]
  n=len(t);best=np.full(n,np.inf);bk=np.zeros(n,int);a=np.zeros_like(t)
  for e in range(8 if j==0 else 9):
   mult=(math.log(2)/512 if j else 355./262144)*(1<<e)
   v=np.clip(np.rint(t/mult),-7,7)*mult
   dv=np.einsum('kij,kj->ki',R,v)-f
   for it in range(3):
    for u in (range(v.shape[1]) if it%2==0 else range(v.shape[1]-1,-1,-1)):
     step=np.clip(np.rint((v[:,u]-dv[:,u]/R[:,u,u])/mult),-7,7)*mult-v[:,u]
     v[:,u]+=step;dv+=step[:,None]*R[:,u,:]
   z=((dv-f)*v).sum(1)
   keep=z<best;best[keep]=z[keep];bk[keep]=e;a[keep]=v[keep]
  return a,bk
 for seed in [offset,X]:
  y=seed.copy()
  for i in range(3):
   if skip!=1:y[:,8:],pr=project(1,y)
   else:y[:,8:]=offset[:,8:]
   if skip!=2:y[:,:8],pa=project(0,y)
   else:y[:,:8]=0
   use=loss(y)<loss(now)
   now[use]=y[use]
 return now
def compress(X,unit):
 a=np.rint(X/unit).astype(int)
 assert np.allclose(a*unit,X)
 j=np.ceil(np.log2(np.maximum(np.max(abs(a),axis=-1)/7.,1.))).astype('i')
 return join4(a/(1<<j[:,None])),j
def one(q,root0,blend,reg,pct,key,mode):
 n,gt,gp,H=root0
 tag=mode+key+f'_{blend}_{reg}_{pct}'
 ix=np.r_[0:8,32:48]if mode!='H'else np.r_[0:5,6:32]
 t=blend/100.;r=t*gt[:,ix]+(1.-t)*gp[:,ix]
 R=H[:,ix[:,None],ix]
 B=R+np.eye(len(ix))*(reg+.01*pct*np.diagonal(R,axis1=1,axis2=2))[:,None,:]
 center=np.zeros_like(r)
 if mode!='H':
  center[:,8:]=split4(q.read)*(1<<q.rpow[:,None])*(math.log(2)/512)
  g=r+np.einsum('kij,kj->ki',B,center)
  x=center+np.linalg.solve(B,r[:,:,None])[:,:,0]
  y=make(x,B,g,center,1 if mode=='A0'else 2 if mode=='A1'else 0)
  w,j=compress(y[:,:8],355./262144)
  d,u=compress(y[:,8:],math.log(2)/512)
  q.read[:]=d
  q.prior[:]=119
  q.prior[:,:8]=119+split4(w)
  q.A[:]=q.slot.astype(int)+(u[q.slot]<<9)+(j[q.slot]<<13)
  q.save(tag)
  assert np.all(j<=7)
 else:
  x=np.linalg.solve(B,r[:,:,None])[:,:,0]
  w,shifts,y=discrete(x,B,r,4,2)
  j=shifts-6;assert np.max(j)<=7
  if np.min(j)<0:
   w=np.rint(w*(2.**np.minimum(j,0))[:,None]).astype(int)
   j=np.maximum(j,0)
   y=w*(355./262144)*(1<<j.astype(int))[:,None]
  a=np.zeros((384,32),int);a[:,ix]=w
  q.prior[:]=(a[:,:16]+7)+(a[:,16:]+7)*16
  q.A[:]=(q.A&8191)+(j[q.slot].astype(int)<<13)
  q.save(tag)
 for a in [x,y]:assert np.isfinite(a).all()
 def gain(z):
  z=z-center;return ((r*z).sum()-.5*quad(B,z).sum())/math.log(2)
 return dict(code=tag,root=key,mode=mode,data=blend,ridge=reg,percent=pct,full=gain(x),estimated=gain(y),sha=sha(work18/(tag+'.dat')))
def fit(key):
 root0=moments(key);rows=[]
 for blend,reg,pct in [(100,256,12),(50,128,6),(25,64,3),(0,16,1)]:
  for mode in (['H','A','A0','A1']if blend==50 else ['A']):
   rows.append(one(Parts(),root0,blend,reg,pct,key,mode))
   print(rows[-1]['code'],round(rows[-1]['estimated'],1),flush=True)
 save18(key+'_models',rows)
def cmd(out,keys):
 vs=[]
 for key in keys:
  b=base[key]
  vs+=[b+'+null',b]+[b+'+'+v['code']for v in tab18(key+'_models')]
  vs+= [b+'+P128']
 args=[work18/'joint18',out]+list(dict.fromkeys(vs))
 with (r18/'logs'/out).open('w')as f:subprocess.run(args,stdout=f,stderr=f,check=True)
 from analysis18 import score
 score(out)
if __name__=='__main__':
 if sys.argv[1]=='test':cmd(sys.argv[2],sys.argv[3:])
 else:
  for k in sys.argv[1:]:fit(k)
