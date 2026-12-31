from twentyeight import *
import numpy as np, math
def data(part):
 r=tab28('latent_'+part);ref={u['i']:u for u in tab27(part+'_mark')}
 assert len(r)==len(ref) and all(u['digest']==ref[u['i']]['digest'] and int(u['pairs'])+int(co[u['i']]['frames'])==int(u['n']) for u in r)
 d=np.fromfile(work28/(part+'.obs'),'<f8').reshape(768,-1)
 x=d[:,:64].reshape(-1,8,8)
 p=d[:,64:192].reshape(-1,16,8);t=d[:,192:320].reshape(-1,16,8)
 xx,xy,yy=np.split(d[:,320:],3,axis=1)
 assert x[:,0,0].sum()==sum(int(u['pairs']) for u in r)
 H=np.zeros((768,16,9,9));H[:,:,0,0]=xx;H[:,:,0,1:]=p;H[:,:,1:,0]=p;H[:,:,1:,1:]=x[:,None];g=np.concatenate([xy[:,:,None],t],2)
 return H,g,yy
def split():
 rows=[]
 for part in ('train','select'):
  for r in tab28('latent_'+part):
   q=co[r['i']];den=int(q['bits'])/100.
   gap=(float(r['current'])-float(r['teacher']))/den
   base=(float(r['current'])-float(r['prior']))/den
   ep=float(r['extra_ep'])/den
   rows.append(dict(i=r['i'],part=part,cfg=q['cfg'],seq=q['seq'],qp=q['qp'],regular=gap,ep=ep,basic=base,captured=base/gap*100 if gap>0 else 0,total=gap+ep,bins=int(r['ep'])*100/(int(r['n'])+int(r['ep'])),skips=100*int(r['gaps'])/int(r['pairs'])))
 return report(rows,'regular ep basic total bins skips'.split(),['part'])
def fit(H,g,cols,style):
 c=np.array(cols);x=H[:,:,c[:,None],c];b=g[:,:,c]
 x+=np.eye(len(cols))*(6+.0006*x.diagonal(axis1=2,axis2=3)[:,:,None,:])
 p=np.linalg.solve(x,b[...,None])[...,0]
 w=np.zeros(g.shape);w[:,:,c]=p
 # Once a decay has been rounded the optimal offset and driving terms change.
 if cols[0]==0:
  a=np.rint(256*p[:,:,0]).clip(0,255)/256.
  y=b[:,:,1:]-x[:,:,1:,0]*a[:,:,None]
  w[:,:,c[1:]]=np.linalg.solve(x[:,:,1:,1:],y[:,:,:,None])[...,0];w[:,:,0]=a
 if style=='byte':
  # Solve the rectangular pair lattice using the optimal decay conditional on each candidate intercept.
  assert cols==[0,1]
  old=np.full(w.shape[:2],1.e9)
  for i in range(-128,128):
   target=i/32
   h=np.rint(256*(b[:,:,0]-target*x[:,:,0,1])/x[:,:,0,0]).clip(0,255)/256.
   loss=h*(x[:,:,0,0]*h+2*x[:,:,0,1]*target-2*b[:,:,0])+target*(target*x[:,:,1,1]-2*b[:,:,1])
   z=loss<old;old[z]=loss[z];w[:,:,0][z]=h[z];w[:,:,1][z]=target
 return w
def integer(w):
 scale=np.array([256.,512.,*([128.]*7)])
 p=np.rint(w*scale).clip(-32767,32767).astype('<i2')
 return p,p/scale
def run(save=True):
 train=data('train');dev=data('select');bank=[];rows=[]
 for label,f in [('none',[]),('lookup',[1]),('one',[0,1]),('byte',[0,1]),('raw',[0,1,4]),('sum',[0,1,2,3]),('innovation',[0,1,2,3,4]),('visible',list(range(9)))]:
  W=fit(*train[:2],f,label)if f else np.zeros_like(train[1])
  p,w=integer(W)
  cost=lambda d:np.sum(np.einsum('...ij,...i,...j->...',d[0],w,w)-2*(d[1]*w).sum(2)+d[2])/d[2].sum()
  rows.append(dict(index=len(rows),model=label,train=cost(train),dev=cost(dev),changed=np.count_nonzero(p),max=int(abs(p[:,:,1:]).max())))
  bank.append(p.transpose(0,2,1))
 b=np.stack(bank).astype('<i2')
 if save:
  for q in rows:print(q)
  summary=split();save28('baseline',summary);save28('autoregression',rows)
  with (work28/'evolution.i16').open('wb')as f:f.write(b.tobytes());f.flush();os.fsync(f.fileno())
 return rows,b
if __name__=='__main__':run()
