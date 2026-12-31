from twentysix import *
import numpy as np,math
from collections import defaultdict,Counter
obstype=np.dtype([('ix','<u4'),*[(k,'<u2')for k in 'src ctx g r part u q y'.split()],*[(k,'<i2')for k in 'amount contrast stage shift'.split()],*[(k,'<i2',(16,)) for k in 'feed history d decay'.split()]])
assert obstype.itemsize==156
def dataset(part):
 assert part in ('train','select')
 samples=tab26(part+'_sample')
 truth={v['i']:v['digest']for v in tab25('sample_'+part)}
 assert len(samples)==len(truth) and set(truth)=={u['i']for u in samples} and all(q['digest']==truth[q['i']]for q in samples)
 a=np.memmap(work26/(part+'.obs'),obstype,'r')
 pos=0;coef=np.zeros((256,2))
 ng=Counter(q['cfg']for q in {v['cfg']+v['seq']:v for v in co.values()if v['part']==part}.values())
 per=Counter((q['cfg'],q['seq'])for q in co.values()if q['part']==part)
 for r in samples:
  z=co[r['i']];assert z['part']==part
  end=pos+int(r['drawn'])
  v=a[pos:end]
  assert int(z['regular'])+int(z['ep'])==int(r['n'])==int(r['active'])+int(r['pass'])
  assert (np.diff(v['ix'].astype(int))>0).all()and v['ix'][-1]<int(r['n'])and np.all(v['src']==int(r['i']))
  cfg=z['cfg'];coef[int(r['i']),int(cfg=='RA')]=int(r['stride'])*100/int(z['bits'])/ng[cfg]/per[cfg,z['seq']]
  pos=end
 assert len(a)==pos and a['q'].max()<=512 and a['r'].max()<49 and a['y'].max()<=1
 return a,coef
def data(a):
 x=a['feed'].astype(float)/512;h=a['history'].astype(float)/512;d=a['d'].astype(float)*math.log(2)/512
 assert abs((x+h)*512).max()<32768
 p=np.minimum(a['q'].astype(float)+.5,512)/512;p[a['q']==512]=.5
 s=a['stage'].astype(int);adjust=(a['part']>=1)&(a['part']<=7)
 der=np.where(adjust,15/16,1.)*(abs(s)<48)
 prob=(a['u'].astype(float)-255.5)/256;prob[a['u']==512]=0
 b=np.column_stack((np.ones(len(a)),prob,a['amount']/64.,a['contrast']/64.))
 return x,h,d,b,p,der
def summary():
 rows=[]
 for key in ['select','train']:
  sample=tab26(key+'_sample');a,c=dataset(key)
  x,h,d,b,p,der=data(a)
  print(key,len(a),x.min(),x.max(),h.min(),h.max(),d.min(),d.max(),p.min(),p.max(),np.mean(der==0))
  for j in range(16):
   u=h[:,j];v=x[:,j];g=d[:,j]
   r=a['decay'][:,j]
   rows.append(dict(part=key,channel=j,meanX=v.mean(),meanH=u.mean(),meanD=g.mean(),stdX=v.std(),stdH=u.std(),stdD=g.std(),corr=np.corrcoef(v,u)[0,1],decay=r.mean(),min=r.min(),max=r.max(),state0=np.mean(u==0),direction0=np.mean(g==0)))
 save26('channels',rows)
if __name__=='__main__':summary()
