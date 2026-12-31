from basis15 import *
from join15 import Metric,quad
import time
columns=dict(shared=list(range(16)),signal=list(range(32,40)),state=list(range(16,32)),blend=list(range(32,40))+list(range(16,24)),later=list(range(32,40))+list(range(24,32)),marginal=list(range(32,40))+list(range(8,16)),double=list(range(32)),full=list(range(40)))
def matrix(tag,part):
 k=tag+'_'+part
 x=np.fromfile(work15/f'{k}.mom',dtype='f8').reshape(1424,1641)
 h=x[:,41:].reshape(1424,40,40);h=h+np.tril(h,-1).transpose(0,2,1)
 f=tab15(k)
 assert sum(int(q['n'])for q in f)==x[:,0].sum() and all(co[q['i']]['part']==part for q in f)
 assert set(q['i']for q in f)==set(i for i,v in co.items()if v['part']==part)
 return x[:,1:41],h,x[:,0]
def solve(g,H,idx,ridge):
 ids=np.asarray(idx);h=H[:,ids[:,None],ids];z=g[:,ids]
 m=h+np.eye(len(ids))*(ridge+.12*np.diagonal(h,axis1=1,axis2=2))[:,None,:]
 a=np.linalg.solve(m,z[:,:,None])[...,0]
 return a,m,z
def observe(name):
 g,H,f=matrix(name,'train');d,Q,n=matrix(name,'select')
 rows=[];w=100./(math.log(2)*sum(int(r['bits'])for r in co.values()if r['part']=='select'))
 for label,ix in columns.items():
  for ridge in [16,64,256,1024]:
   x,A,b=solve(g,H,ix,ridge)
   score=np.sum(x*d[:,ix]);den=quad(Q[:,np.array(ix)[:,None],ix],x).sum()
   rows.append(dict(model=name,label=label,ridge=ridge,k=len(ix),signal=score*w,cost=den*w,gain=(score-.5*den)*w))
 for k,z in by(rows,lambda v:v['label']).items():print(name,k,*[round(r['gain'],5)for r in z])
 return rows
def train(code,key,k,ridge=64,iterations=7):
 g,H,f=matrix(code,'train');x,M,r=solve(g,H,columns[key],ridge)
 metric=Metric(x,M)
 s=metric.plant(k)
 levels=np.array([355./(2**24)*(1<<j)for j in range(3,11)])
 def out(z,depth,m,v):
  # optimal power per row under quadratic distortion
  val=np.full(len(z),1e20);code=np.zeros_like(z,dtype='i1');ep=np.zeros(len(z),dtype='u1')
  for j,quant in enumerate(levels):
   w=np.clip(np.rint(z/quant),-127,127)
   u=w*quant
   a=np.einsum('nij,nj->ni',m,u)-v
   for t in range(depth):
    for l in range(z.shape[1]):
     delta=np.clip(w[:,l]-np.rint(a[:,l]/(quant*m[:,l,l])),-127,127)-w[:,l]
     w[:,l]+=delta;u[:,l]+=delta*quant;a+=m[:,l,:]*(quant*delta)[:,None]
   cost=np.einsum('ni,ni->n',u,a-v)
   use=cost<val;val[use]=cost[use];ep[use]=j;code[use]=w[use].astype('i1')
  return code,ep
 w,h=out(x[s],1,M[s],r[s]);history=[]
 for i in range(iterations+1):
  p=w*levels[h,None]
  d=metric.table(p);z=d.argmin(axis=1);history.append(d.min(axis=1).sum())
  if i==iterations:break
  m,v=metric.aggregate(z,k);u=np.linalg.solve(m,v[:,:,None])[:,:,0]
  ww,hh=out(u,1,m,v)
  t=ww*levels[hh,None]
  q=(quad(m,t-p)+2*np.einsum('ni,ni->n',np.einsum('nij,nj->ni',m,p)-v,t-p))<0
  w[q]=ww[q];h[q]=hh[q]
 z=np.where(f==0,0,z)
 # Zero row for IDs absent from fitting. All other rows use 1..k.
 z=(z+(f>0)).astype('u1' if k<256 else '<u2')
 b=z.tobytes()+bytes([3])+(h+3).tobytes()+bytes(w.shape[1])+w.tobytes()
 tag=code+'_'+key+'_'+str(k)+'_'+str(ridge)
 dump(work15/(tag+'.head'),b)
 assert np.max(np.diff(history))<.0001
 return dict(tag=tag,model=code,key=key,k=k,ridge=ridge,width=x.shape[1],bytes=len(b),first=history[0],loss=history[-1],sig=hashlib.sha256(b).hexdigest())
def serialize(tasks,label):
 start=time.monotonic();spec=[]
 for t in tasks:
  r=train(*t);spec.append(r);print(r['tag'],r['bytes'],round(r['loss'],3),round(time.monotonic()-start,3),flush=True)
 save15('spec_'+label,spec)
if __name__=='__main__':
 if sys.argv[1]=='probe':save15('probe',sum([observe(k)for k in sys.argv[2:]],[]))
 if sys.argv[1]=='fit':serialize([(k,q,255)for k in sys.argv[2:]for q in ['shared','state','signal','blend','later','marginal']],sys.argv[2])
