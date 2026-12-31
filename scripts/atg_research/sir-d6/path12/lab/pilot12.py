from twelve import *
import numpy as np
def prepare():
 a=np.fromfile(work12/'link.w',dtype='f').reshape(24,4,60)
 w=np.zeros((6,4,6,2))
 for j in range(3):
  for k in range(6):
   w[j,:,k,:]=a[15+j,:,10*k:10*k+2]
   w[3+j,:,k,1]=a[3+j,:,10*k+1]
 out=np.clip(np.rint(w*(32*16/np.log(2.))),-1023,1023).astype('<i2')
 print('peak',abs(out).max())
 with (work12/'lag12.dat').open('wb')as f:out.tofile(f);f.flush();os.fsync(f.fileno())
def score():
 a=tab12('lag_score')
 for r in a:
  x=co[r['i']];assert x['part']=='select'
  r.update(cfg=x['cfg'],seq=x['seq'],qp=x['qp'],activation=100*int(r['active'])/max(1,int(r['n'])))
 f=['gain','activation','a','b0','c','d0'];k=['k','d','b','size']
 agg=report(a,f,k);seq=report(a,f,k+['seq'])
 for r in agg:
  q=[x['gain']for x in seq if all(r[y]==x[y] for y in k+['cfg'])]
  r.update(low=min(q),high=max(q),positive=sum(z>0 for z in q))
 for t,v in by(agg,lambda r:(r['k'],r['d'],r['b'])).items():
  print(*t,v[0]['size'],*(round(q['gain'],6)for q in v))
 save12('lag_comp',agg);save12('lag_clip',seq)
if __name__=='__main__':prepare();subprocess.run([work12/'pilot12'],check=True);score()
