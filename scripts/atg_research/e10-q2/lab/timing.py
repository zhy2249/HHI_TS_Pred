from native import *
from bench import primary,extra,rounds,cores
def compute():
 seq=idx(get('schedule'),'case','serial')
 items=get('cpu');assert len(items)==2336 and set(seq)==set(idx(items,'case','serial'))
 by={}
 h={k:appid(app)for k,app in [('Current',anchor),('Previous',previous),('Q2',dec)]}
 for x in items:
  k=x['case'];name=x['name'];r=seq[k,x['serial']]
  assert all(x[t]==r[t]for t in ['name','core','round','block'])
  assert x['frames']==cases[k]['frames']and x['status']=='0'and int(x['core'])==cores[k]
  assert x['app']==h.get(name,h['Q2']) and x['stream']==record['R-F'if name=='Previous'else name,k]['digest']
  f=root/'clock'/k/(x['serial']+'.log')
  assert sha(f)==x['log']and re.findall(r'\[MD5:([\w,]+),\(OK\)\]',f.read_text())==md(k)
  if x['round']!='0':by[x['block'],k,name,int(x['round'])]=float(x['cpu'])
 def value(st,k,name,n=0):
  if n:return by[st,k,name,n]
  return stats.median(value(st,k,name,j+1)for j in range(rounds[st]))
 agg=[];pts=[];rvs=[];rand=[]
 for st,variants in [('main',primary),('extra',extra)]:
  for cfg in cfgs:
   ks=[k for k in main if k.startswith(cfg+'_')];assert len(ks)==8
   for tag in ['Current','R-Pair','R-F']:
    residual=[100*(value(st,k,tag,r+1)/value(st,k,tag)-1)for k in ks for r in range(rounds[st])]
    p0=stats.quantiles(residual,n=10,method='inclusive')
    rand.append(dict(block=st,cfg=cfg,name=tag,p10=p0[0],p90=p0[-1],mad=stats.median(abs(x)for x in residual)))
   for tag in variants:
    refs=['Current']
    if tag not in ['Current','Previous']:
     refs+=['R-'+tag.split('-')[1]]
     if tag.endswith('-F')and st=='main':refs+=['Previous']
     if st=='main':refs+=['S-'+tag.split('-')[1]]
    for ref in dict.fromkeys(refs):
     def calc(keys0,r=0):
      y,x,cur=[sum(value(st,k,u,r)for k in keys0)for u in (tag,ref,'Current')]
      return dict(test_s=y,anchor_s=x,current_s=cur,pct=100*y/x,change_pp=100*(y-x)/cur)
     head=dict(block=st,cfg=cfg,name=tag,ref=ref);d=calc(ks)
     q=[dict(**head,case=k,core=cores[k],**calc([k]))for k in ks]
     v=[dict(**head,round=i+1,**calc(ks,i+1))for i in range(rounds[st])]
     leave=[calc([k for k in ks if k!=s])['pct']for s in ks];peak=max(q,key=lambda o:o['pct'])
     agg.append(dict(**head,**d,rounds=rounds[st],low=min(x['pct']for x in v),high=max(x['pct']for x in v),leave_low=min(leave),leave_high=max(leave),wins=sum(x['pct']<100 for x in q),peak=peak['pct'],worst=peak['case']))
     rvs+=v;pts+=q
 for k,x in [('timing',agg),('elapsed',pts),('iterations',rvs),('noise',rand)]:write(tables/(k+'.csv'),x)
 for x in agg:
  if x['block']=='main' and x['name']!=x['ref']and not x['ref'].startswith('S-'):log(x['cfg'],x['name'],x['ref'],*[round(x[u],3)for u in ('pct','low','high')])
def join():
 a=idx(get('timing'),'block','cfg','name','ref')
 z=idx(get('summary'),'name','scope','cfg')
 cost=idx(get('cost'),'name','scope','cfg')
 res=[]
 for tag in ['R','S','K','L','T','J','G','V','A','U','P','H','B','O','D','Lock','Abs','Gate','Sign','Equal','Alone','SK','KS','ST','TS']:
  for u in ['06','14','Pair','F']:
   n=tag+'-'+u
   if n not in links:continue
   v=real(n);r='R-'+u
   for cfg in cfgs:
    q=tab[v,];y=cost[v,'main',cfg];panel='LB7'if cfg=='LB'else'RAC'
    stage=next((s for s in ('main','extra')if (s,cfg,v,'Current')in a),'')
    sec=a.get((stage,cfg,v,'Current'),{});rel=a.get((stage,cfg,v,r),{})
    item=dict(variant=tag,unit=u,name=v,cfg=cfg,id=q['id'],sps=q['sps'],ref=r,n=q['n'],weight_B=q['weight_B'],pair_B=q['bytes_pair'],scope=q['scope'],trail=q['trail'])
    for scope in ('main','hold','extra','later',panel):
     t=z[v,scope,cfg];label='extended'if scope==panel else scope
     item[label]=t['vs_current'];item[label+'_delta']=t['delta'];item[label+'_wins']=t['wins'];item[label+'_points']=t['points']
    item.update(batch=stage,seconds=sec.get('test_s',''),cpu=sec.get('pct',''),vs_parent=rel.get('pct',''),low=rel.get('low',''),high=rel.get('high',''),slower100=('Y'if float(rel.get('pct',100))>100 else'N')if rel else'',mean_loads=y['per_target'],per_bin=y['per_regular'],peak=y['peak'])
    res.append(item)
 write(tables/'key.csv',res)
if __name__=='__main__':compute();join()

