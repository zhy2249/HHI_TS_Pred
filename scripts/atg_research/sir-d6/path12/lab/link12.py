from twelve import *
import numpy as np
def total():
 S=np.zeros((4,60*61+1))
 for r in tab12('direct_train'):
  a=np.fromfile(work12/(r['i']+'.link'),dtype='f8').reshape(S.shape)
  assert a[:,-1].sum()==int(r['n']) and co[r['i']]['part']=='train'
  S+=a
 return S
def prepare(S):
 h=S[:,60:-1].reshape(-1,60,60);a=h+np.tril(h,-1).transpose(0,2,1);g=S[:,:60]
 w=np.zeros((24,4,60));names=[]
 for ix0 in [(0,),(1,),(3,),(4,),(5,),(0,1),(0,1,6,7),tuple(range(10))]:
  for choice in [4,5,6]:
   ix=np.array([j+10*m for m in range(choice)for j in ix0])
   k=len(names);d=a[:,ix[:,None],ix];u=g[:,ix]
   R=d+np.eye(len(ix))*(2+.015*np.diagonal(d,axis1=1,axis2=2))[:,None,:]
   w[k][:,ix]=np.linalg.solve(R,u[:,:,None])[:,:,0]
   names.append(dict(key=k,axes=[4,6,12][choice-4],terms='x'.join(str(x)for x in ix0),weight=4*len(ix)))
 save12('link_spec',names)
 with (work12/'link.w').open('wb')as f:w.astype('f').tofile(f);f.flush();os.fsync(f.fileno())
def charge():
 rows=tab12('link_site')
 for r in rows:
  i=co[r['i']];assert i['part']=='select';r.update(cfg=i['cfg'],seq=i['seq'],qp=i['qp'])
 fields='a b c d gain'.split();byseq=report(rows,fields,['key','seq']);summary=report(rows,fields,['key'])
 labels=tab12('link_spec')
 for v in summary:
  q=[r['gain']for r in byseq if r['key']==v['key'] and r['cfg']==v['cfg']]
  v.update(**labels[int(v['key'])],weak=min(q),high=max(q),wins=sum(y>0 for y in q))
 save12('link_clips',byseq);save12('link_score',summary)
 for k,s in by(summary,lambda v:v['key']).items():print(k,s[0]['axes'],s[0]['terms'],*(f"{v['gain']:.5f}"for v in s))
if __name__=='__main__':
 prepare(total());subprocess.run([work12/'link12','select'],check=True);charge()

