from twentyfive import *
import numpy as np,math
def readhist(part):
 base={q['i']:q for q in tab25('charge_'+part)if q['mask']=='0'}
 rows=tab25('sample_'+part)
 assert len(rows)==len(base)and all(base[q['i']]['digest']==q['digest']for q in rows)
 a=np.fromfile(work25/(part+'.solo'),'<f8').reshape(7,64,32,8)
 assert np.all(a[0].sum((1,2))==sum(int(v['events'])for v in rows))
 return a[1:4],a[4:],100/math.log(2)/sum(int(co[v['i']]['bits'])for v in rows)
def analyze(save=True):
 gt,wt,ct=readhist('train');gv,wv,cv=readhist('select')
 result=[]
 for idx,label in enumerate(['Current','Z4','Joint24']):
  v=(gt[idx]/(wt[idx]+32)).clip(-1.5,1.5)
  train=(v*(gt[idx]-.5*wt[idx]*v)).sum(1)*ct
  valid=(v*(gv[idx]-.5*wv[idx]*v)).sum(1)*cv
  for n in range(64):
   r=valid[n]
   result.append(dict(base=label,field=n,fit=train[n].sum(),estimate=r.sum(),sig=r[0],first=r[1],high=r[2:].sum()))
  print(label,'base',valid[0].sum())
  for key in ('fit','estimate'):
   print(key,[(q['field'],round(q['fit'],4),round(q['estimate'],4))for q in sorted(result[-64:],key=lambda r:-r[key])[:8]])
 if save:save25('one_axis',result)
 else:assert tab25('one_axis')==[{k:str(v)for k,v in r.items()}for r in result]
 return result
if __name__=='__main__':analyze()
