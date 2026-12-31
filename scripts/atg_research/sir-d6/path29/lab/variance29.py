from twentynine import *
import split29
import numpy as np
def calc(save=True):
 plan=split29.setup(False)
 samples=tab29('split_ids')
 byplan=by(samples,lambda s:s['name'])
 rows=tab29('split')
 ids=list(byplan.keys())
 assert sorted(ids)==sorted(['Full','A','B','A2','B2','OnlyLB','OnlyRA'])
 assert all(c['part']=='train'for r in samples for c in [co[r['i']]])
 select={w['i']for w in co.values()if w['part']=='select'}
 assert {u['i'] for u in rows}==select and len(select)==25 and len(rows)==200
 assert set((s['seq'],s['qp'])for s in byplan['OnlyLB'])==set((s['seq'],s['qp'])for s in byplan['OnlyRA'])
 pairs={(r['i'],r['name']):r for r in rows};assert len(pairs)==200
 prior={r['i']:r for r in tab29('merge')if r['name']=='V160'}
 inc={(v['name'],v['i']):float(v['net'])for v in tab29('split_points')}
 for i in select:
  x=pairs[i,'Full'];a=pairs[i,'Lite28'];p=prior[i];b=int(co[i]['bits'])
  assert all(x[k]==p[k]for k in ('verified','payload','digest','first'))
  for q in ids:
   r=pairs[i,q];assert int(r['verified'])==int(co[i]['regular'])
   assert abs(inc[q,i]-100*(int(a['payload'])-int(r['payload']))/b)<1.e-11
 for ext in ['real','act']:
  assert sha(work29/('SFull.'+ext))==sha(work29/('R1e12.'+ext))
 out=[]
 for name in ids:
  f=work29/('S'+name+'.act');r=np.fromfile(f,'<i2').reshape(37,2,16)[:,1,:8]
  other=np.fromfile(work29/'R1e12.act','<i2').reshape(37,2,16)[:,1,:8]
  for cfg in ('LB','RA'):
   z={k for k in select if co[k]['cfg']==cfg}
   l=by(sorted(z),lambda k:co[k]['seq'])
   average=lambda key:mean(mean(inc[key,i]for i in sub)for sub in l.values())
   delta=lambda k:inc[name,k]-inc['Full',k]
   v=average(name);ref=average('Full')
   out.append(dict(name=name,cfg=cfg,clips=len(l),streams=len(z),per=100*v/ref,absolute=v,vsFull=v-ref,meanDiff=mean(mean(abs(delta(i))for i in s)for s in l.values()),minDiff=min(delta(k)for k in z),maxDiff=max(delta(k)for k in z),best=sum(delta(k)>0 for k in z),positive=sum(inc[name,k]>0 for k in z),modified=np.count_nonzero(r!=other),hash=sha(f)))
 order=[]
 for (name,cfg,seq),x in by(tab29('split_points'),lambda z:(z['name'],z['cfg'],z['seq'])).items():
  avg=lambda m:mean(inc[m,q['i']]for q in x)
  order.append(dict(name=name,cfg=cfg,seq=seq,n=len(x),gain=avg(name),delta=avg(name)-avg('Full'),keep=100*avg(name)/avg('Full')))
 freq=[]
 for cfg in ('LB','RA','all'):
  t=by([q for q in byplan['Full']if cfg in (q['cfg'],'all')],lambda r:r['seq'])
  n=sorted([(sum(int(v['regular'])for v in items),k,len(items))for k,items in t.items()],reverse=True)
  total=sum(v[0]for v in n)
  for j,(size,seq,count)in enumerate(n):
   freq.append(dict(cfg=cfg,rank=j+1,seq=seq,n=count,regular=size,share=100*size/total,cumulative=100*sum(v[0]for v in n[:j+1])/total))
 for key,x in [('sensitivity',out),('source_effect',order),('source_counts',freq)]:
  if save:save29(key,x)
  else:assert tab29(key)==[{k:str(v)for k,v in row.items()}for row in x]
 return out
if __name__=='__main__':
 for q in calc():print(q['name'],q['cfg'],*[round(q[k],6)for k in ('absolute','vsFull','meanDiff','per','positive','modified')])
