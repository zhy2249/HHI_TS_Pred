from core import *
def analyze(x):
 a=[float(t['cpu'])for t in x]
 m0=stats.median(a);u=sorted(a);q=stats.quantiles(u,n=10,method='inclusive')
 return m0,dict(cpu=m0,min_cpu=u[0],p10_cpu=q[0],p90_cpu=q[-1],max_cpu=u[-1],p10_ratio_pct=q[0]/m0*100,p90_ratio_pct=q[-1]/m0*100,mad_pct=stats.median(abs(y/m0-1)for y in a)*100)
def new(req):
 data=[];bycfg=[]
 for cfg in req:
  joint=[]
  for case in rows(meta/'catalog.csv'):
   if case['config']!=cfg:continue
   k=case['case']
   samples=rows(root/'tests/clock'/k/'all.csv')
   cur=[q for q in samples if q['kind'].startswith('family') and q['model']=='Current']
   assert len(cur)==20 and len({t['core']for t in cur})==1
   med,counts=analyze(cur);joint.extend([float(t['cpu'])/med*100 for t in cur])
   data.append(dict(cfg=cfg,case=k,core=cur[0]['core'],**counts))
  assert len(joint)==160
  q=stats.quantiles(joint,n=10,method='inclusive')
  bycfg.append(dict(cfg=cfg,repeats=len(joint),p10=q[0],p90=q[-1],med_abs_dev=stats.median(abs(t-100)for t in joint)))
  log(cfg,bycfg[-1])
 if len(req)==2:write(tables/'jitter.csv',data);write(tables/'jitter_by_cfg.csv',bycfg)
if __name__=='__main__':new(sys.argv[1:]or['LB','RA'])
