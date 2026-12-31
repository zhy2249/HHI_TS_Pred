from ten import *
def metric(t):
 z=tab10("screen"+t)
 full=[]
 for (i,f),rows in by(z,lambda a:(a['i'],a['feature'])).items():
  a=co[i]
  full.append(dict(i=i,cfg=a['cfg'],seq=a['seq'],feature=f,score=sum(float(r['score'])for r in rows)))
 agg=report(full,['score'],['feature'])
 sl=report(full,['score'],['feature','seq'])
 a0={r['cfg']:r['score']for r in agg if r['feature']=='task'}
 for r in agg:
  v=[row['score']for row in sl if row['cfg']==r['cfg']and row['feature']==r['feature']]
  r.update(gain=r['score']-a0[r['cfg']],low=min(v),high=max(v),positive=sum(x>0 for x in v))
 save10('cv'+t,agg);save10('slices'+t,sl)
 for cfg in ['LB','RA']:
  a=sorted([r for r in agg if r['cfg']==cfg],key=lambda r:-r['score'])
  print(cfg,[(r['feature'],round(r['score'],4),r['positive']) for r in a[:10]],round(a0[cfg],4))
 p=report([dict(i=r['i'],cfg=co[r['i']]['cfg'],seq=co[r['i']]['seq'],feature=r['feature'],t=r['t'],score=r['score'])for r in z],['score'],['feature','t'])
 save10('role'+t,p)
if __name__=='__main__':
 for t in sys.argv[1:]:metric(t)

