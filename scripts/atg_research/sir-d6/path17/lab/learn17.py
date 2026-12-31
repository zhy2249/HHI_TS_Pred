from charge17 import *
import math
rate=355./(2.**22)
families=dict(
  base=list(range(16)),
  curved=[0,1,2,3,4,37,6,39,*range(8,16)],
  total=[0,1,2,3,4,35,6,39,*range(8,16)],
  center=[0,1,2,3,4,35,6,38,*range(8,16)],
  norm=[0,1,34,3,4,37,6,41,*range(8,16)],
  dynamic=[0,1,34,3,4,35,6,39,*range(8,16)],
  rigid=[0,1,2,3,4,37,6,39,*range(8,16)],
  bend=[0,1,2,3,4,37,6,35,*range(8,16)],
  adaptive=list(range(16)))
def readmom(part,code):
 n=96;f=np.fromfile(work17/f'{part}{code}.mom',dtype='<f8').reshape(49,-1)
 m=f[:,n:-1].reshape(-1,n,n);m=m+np.tril(m,-1).swapaxes(1,2)
 r=tab17('base_'+part+code);assert len(set(x['i'] for x in r))==len(r)==(25 if part=='select'else 77)
 assert sum(int(x['active'])for x in r)==f[:,-1].sum()
 if part=="select":
  base={x['i']:x for x in tab17('ablation')if x['id']==code[:-1]}
  assert all(v['hash']==base[v['i']]['hash']for v in r)
 return f[:,:n].copy(),m,f[:,-1]
def unroll(key):
 f=families[key];return [list(dict.fromkeys([f[j],16+j]+([j,32+j]if key=='adaptive'else[])))for j in range(16)]
def solve(g,h,reg,key,limit):
 b=np.diag(h);M=h+np.diag(reg*b+np.mean(b)*1e-5+1e-4)
 def eval0(p):
  ii=np.r_[p,p+48] if limit==2 else p+48*(limit==1)
  v=g[ii];c=np.linalg.solve(M[ii[:,None],ii],v)
  return c@v,c,ii
 options=unroll(key)
 initial=[np.asarray(families[key],int),np.arange(16)+16] if key!='rigid'else[np.asarray(families[key],int)]
 best=-np.inf
 for ids in initial:
  score,x,ii=eval0(ids);base=score
  if key!='rigid':
   for t in range(3):
    old=score
    for j in (range(16)if not t%2 else reversed(range(16))):
     for q in options[j]:
      if ids[j]==q:continue
      u=ids.copy();u[j]=q;r,v,k=eval0(u)
      if r>score+1e-7:score=r;ids=u;x=v;ii=k
    if score<=old+1e-7:break
  if score>best:best=score;sel=ids;vals=x;ind=ii
 w=np.zeros(96);w[ind]=vals
 return sel,w,best
def compress(W,prec):
 limit=(1<<(prec-1))-1
 v=[];error=[];hi=12 if prec==4 else 8
 for e in range(hi+1):
  u=np.clip(np.rint(W/(1<<e)),-limit,limit)
  error.append(np.square(W-u*(1<<e)).sum(-1));v.append(u)
 idx=np.argmin(error,axis=0)
 code=np.stack(v)[idx,np.arange(len(W))[:,None],np.arange(W.shape[1])]
 return code.astype('i1'),idx,code*(1<<idx)[:,:,None]
def optimize(code):
 G,H,n=readmom('train',code);g,h,n0=readmom('select',code)
 spec=[(k,.32,2)for k in families]+[('curved',x,2)for x in [.075,.15,.65,1.3]]+[('total',.15,2),('curved',.32,1),('curved',.32,0)]
 pop=[];profiles=[];weight=[];trace=[]
 scale=100/math.log(2)/sum(int(x['bits'])for x in co.values()if x['part']=='select')
 orig=sum(float(x['bits'])for x in tab17('base_select'+code))
 start=sum(float(x['cost'])for x in tab17('ablation')if x['id']=='0')
 loss=(orig-start)*scale*math.log(2)
 for k,reg,limit in spec:
  r=[solve(G[t],H[t],reg,k,limit)for t in range(49)]
  ix=np.array([q[0]for q in r]);mat=np.array([q[1]for q in r]);tags=np.arange(49)[:,None]
  coefs=np.stack([mat[tags,ix],mat[tags,ix+48]],1)
  for prec in [8,4]if k in ('curved','total','adaptive')and reg==.32 else [8]:
   signs,step,real=compress(coefs/rate,prec)
   v=np.zeros_like(g);v[tags,ix]=rate*real[:,0,:];v[tags,ix+48]=rate*real[:,1,:]
   q=np.sum(g*v,1)*scale;w=np.einsum('ki,kij,kj->k',v,h,v)*scale
   pos=len(pop)
   pop.append(dict(num=pos,code=code,feature=k,reg=reg,clocks=limit,prec=prec,removed=loss,linear=q.sum(),cost=w.sum(),net=q.sum()-.5*w.sum()-loss,best=q.sum()/(w.sum()+1e-20)))
   weights=np.concatenate([ix[:,None,:],real],axis=1)
   weight.append(weights)
   for t in range(49):
    trace.append(dict(num=pos,task=t,n=int(n[t]),look=' '.join(map(str,ix[t])),linear=q[t],cost=w[t],score=q[t]-.5*w[t]))
 save17('screen_'+code,pop);save17('axis_'+code,trace)
 with (work17/('trial_'+code+'.int')).open('wb')as f:np.stack(weight).astype('<i2').tofile(f);f.flush();os.fsync(f.fileno())
 print(code,'base',loss,'best',*[ (r['num'],r['feature'],round(r['net'],6),round(r['best'],3))for r in sorted(pop,key=lambda z:-z['net'])[:4]],flush=True)
if __name__=='__main__':
 for c in sys.argv[1:]:optimize(c)
