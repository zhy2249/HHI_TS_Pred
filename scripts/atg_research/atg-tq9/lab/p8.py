from base import *
def extract():
 src=P(os.environ['Q'])/'materials/detail'
 for i,t in enumerate(read(B/'inputs_q.csv')):
  p=src/t['case'];assert sha(p/'prices.npz')==t['sha_prices']
  t1=np.load(p/'prices.npz')['price'].T;vis=read(p/'audit.csv');vx=[]
  for a in vis:
   off=int(a['offset']);z=t1[off:off+int(a['cand'])]
   pick=(z[:,0]<=3)&(z[:,0]>0)&(z[:,8]!=0)&(z[:,4]<=8*(1<<15))
   assert np.all(z[pick,4]>=0)
   y=np.where(pick)[0];u=y[np.argsort(z[y,4],kind='stable')[:8]]
   score=np.zeros((8,7))
   if len(u):
    score[:len(u)]=np.column_stack([z[u,4],(z[0,10]-z[u,10])/float(a['lam']),(z[0,11]-z[u,11])/32768,z[u,0],z[u,5]!=z[0,5],z[u,2],z[u,8]])
   vx.append(score)
  np.savez_compressed(B/f'y{i}.npz',v=vx)
def final():
 out=[]
 for i in range(6):
  p=np.load(B/f'p{i}.npz')['h'];v=np.load(B/f'y{i}.npz')['v'];h=np.load(B/f's{i}.npz')['t'];u=p[:,0].astype(int);f=np.load(B/f'v{i}.npy')
  keep=h[u,12]==0;c=100/int(rows[i]['whole_bits']);w=p[:,1];N=len(h)
  s=v[:,:,1]+v[:,:,2];nz=v[:,:,3]>0
  assert np.allclose(np.where(p[:,9::2]<=8,p[:,10::2],0.),s.clip(0))
  hit=(s>0)&keep[:,None]
  late=nz&(v[:,:,4]==0)
  g=s.clip(0).max(1)*keep;best=s.argmax(1);a=v[np.arange(len(v)),best];cnt=nz.sum(1)*keep
  val=lambda t:c*w@(t*keep)
  b=np.full(N,1e20);d=np.zeros(N);np.minimum.at(b,u,g);np.maximum.at(d,u,g)
  cost4=np.maximum(0,s[:,:4].max(1))
  row=dict(i=i,tu=N,g=val(g),low=c*b.sum(),high=c*d.sum(),first=val(g*(p[:,2]==0)),rest=val(g*(p[:,2]!=0)),intra=val(g*(h[u,8]>0)),other=val(g*(h[u,8]==0)),D=val(a[:,1]*(g>0)),R=val(a[:,2]*(g>0)),wins=float(w@(g>0)),evals=float(w@cnt),callsPerTU=float(w@cnt/N),top4=val(cost4),sameL=val(np.where(late,s,0.).clip(0).max(1)),onlyEnd=val(np.where(v[:,:,3]==1,s,0.).clip(0).max(1)),lost=val(np.where(v[:,:,3]==3,s,0.).clip(0).max(1)),filter=val(g*(f[:,4]>0)))
  for x in [.05,.1,.25,.5,1.,2.]:
   row['penalty'+str(x)]=val((g-x).clip(0))
  out.append(row)
 write('p8',out)
 print({k:round(float(np.mean([t[k]for t in out])),6)for k in out[0]})
if __name__=='__main__':
 import sys
 if 'copy'in sys.argv:extract()
 final()
