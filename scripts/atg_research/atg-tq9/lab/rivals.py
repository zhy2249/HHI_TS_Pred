from base import *
def authorize():
 q=P(os.environ['Q'])/'materials/detail'
 for i,r in enumerate(read(B/'inputs_q.csv')):
  a=q/r['case'];assert sha(a/'prices.npz')==r['sha_prices']and sha(a/'audit.csv')==r['sha_audit']
  z=np.load(a/'prices.npz')['price'].T
  visits=read(a/'audit.csv');h=[];u=[]
  for t in visits:
   t0=int(t['offset']);k=z[t0:t0+int(t['cand'])]
   assert k[0,0]==0
   score=(k[0,10]-k[:,10])/float(t['lam'])+(k[0,11]-k[:,11])/32768
   real=(k[:,0]>=1)&(k[:,0]<=3)&(k[:,8]>0)
   # Store the eight lowest excess-cost valid records plus hindsight maxima.
   order=np.where(real)[0];ii=order[np.argsort(k[order,4],kind='stable')[:8]]
   g=lambda m:np.max(score[m&real],initial=0.)
   tdata=list(it.chain.from_iterable([[k[v,4]/32768,max(0,score[v])]for v in ii]))+[1e6,0.]*(8-len(ii))
   h.append([int(t['id']),float(t['weight']),int(t['poc']),len(order),g(k[:,0]<=3),g(k[:,0]<=1),g((k[:,0]<=2)|(k[:,2]<=1)),g(k[:,5]==k[0,5]),g(k[:,5]!=k[0,5]),*tdata])
  np.savez_compressed(B/f'p{i}.npz',h=h)
def evaluate():
 out=[]
 for i in range(6):
  d=np.load(B/f'p{i}.npz')['h'];w=d[:,1];M=w.sum();c=100/int(rows[i]['whole_bits'])
  def pct(v):return c*w@v
  assert np.allclose(np.bincount(d[:,0].astype(int),w),1)
  g=d[:,4];priority=d[:,9];y=d[:,10];b=np.argsort(-g,kind='stable');a=np.argsort(priority,kind='stable')
  r=dict(i=i,tu=int(round(M)),entries=len(d),options=w@d[:,3]/M,best=pct(g),first=pct(g*(d[:,2]==0)),oldEnd=pct(d[:,5]),lastTwo=pct(d[:,6]),sameL=pct(d[:,7]),otherL=pct(d[:,8]),mustChangeL=pct(g-d[:,7]),positive=w@(g>0)/M,min1=pct(y),min2=pct(d[:,10:13:2].max(1)),min4=pct(d[:,10:17:2].max(1)),min8=pct(d[:,10::2].max(1)))
  for k in (1,2,5,10,25,50):
   for name,order,res in [('bound',b,g),('cheap',a,y),('exactAfterGate',a,g)]:
    budget=np.clip(k/100*M-(np.cumsum(w[order])-w[order]),0,w[order])
    r[name+str(k)]=c*budget@res[order]
  out.append(r)
 write('rivals',out)
 print({k:round(float(np.mean([t[k]for t in out])),5)for k in out[0]})
if __name__=='__main__':
 import sys
 if 'copy'in sys.argv:authorize()
 evaluate()
