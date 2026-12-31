from data import *
d={r['i']:r for r in load('cohort')if r['part']=='train'}
def rank():
 a=load('coeff_survey');assert len(a)==77*44*2*8;res=[]
 for (ext,tag),z in by(a,lambda v:(v['granularity'],v['metric'])).items():
  for cfg in ['LB','RA']:
   pool=[x for x in z if d[x['i']]['cfg']==cfg];scores={}
   for l,subset in by(pool,lambda v:v['level']).items():
    pop=by(subset,lambda v:d[v['i']]['seq'])
    scores['g'+l]=mean(mean(100*float(x['actual'])/int(d[x['i']]['bits'])for x in v)for v in pop.values())
   total=sum(scores.values());res.append(dict(metric=tag,cfg=cfg,detail=ext,total=total,sig=scores['g0'],amp=total-scores['g0'],**scores))
 save('coeff_summary',res)
 for ext in ('0','1'):
  pa=by([x for x in res if x['detail']==ext],lambda v:v['metric'])
  for k in ['total','sig','amp']:
   best=sorted(pa,key=lambda nm:-mean(x[k]for x in pa[nm]))[:8]
   print(ext,k,' '.join(nm+':'+','.join('%.4f'%a[k]for a in pa[nm])for nm in best))
if __name__=='__main__':rank()
