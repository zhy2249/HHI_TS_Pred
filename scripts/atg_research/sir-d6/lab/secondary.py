from data import *
d={r['i']:r for r in load('cohort')if r['part']=='train'}
def aligned():
 scores=[]
 for name,z in by(load('aligned_train'),lambda a:(a['span'],a['scale'])).items():
  assert len(z)==len(d)
  for cfg in ('LB','RA'):
   sel=[r for r in z if d[r['i']]['cfg']==cfg];arr=by(sel,lambda x:d[x['i']]['seq'])
   rate=lambda r,q:100*float(r[q])/int(d[r['i']]['bits'])
   val={q:mean(mean(rate(r,q)for r in v)for v in arr.values())for q in list(z[0])[4:]}
   scores.append(dict(span=name[0],scale=name[1],cfg=cfg,n=len(arr),**val,vs_solo=val['joint']-val['solo'],wins=sum(mean(rate(r,'joint')for r in v)>0 for v in arr.values())))
 save('aligned_summary',scores)
 for r in scores:print(r['span'],r['scale'],r['cfg'],*[round(r[v],6)for v in ('joint','negative','solo','vs_solo')])
def ep():
 z=load('ep');assert len(z)==12*len(d)
 t=[]
 for cfg in ['LB','RA']:
  T=[r for r in z if d[r['i']]['cfg']==cfg];bins=list(T[0])[2:]
  for category,group in by(T,lambda r:r['category']).items():
   rows=by(group,lambda r:d[r['i']]['seq'])
   vals={k:mean(mean(float(w[k])*100/int(d[w['i']]['bits'])for w in l) for l in rows.values())for k in bins}
   t.append(dict(cfg=cfg,category=category,**vals))
  t.append(dict(cfg=cfg,category='all',**{k:sum(w[k]for w in t if w['cfg']==cfg)for k in bins}))
 save('ep_summary',t)
 for v in t:print(v['cfg'],v['category'],*[round(v[k],5)for k in ['n','site','step','length','rice','order','prev','cl']])
if __name__=='__main__':aligned();ep()
