from rates import *
def detect():
 vis=co.defaultdict(co.Counter);sigs=co.defaultdict(set)
 groups=co.defaultdict(co.Counter)
 obs=get('collisions');pmap=idx(get('main'),'plan','sample','cfg')
 def samples(r):
  case=cases0[int(r['case_id'])]
  for w in pools(case,'full'):
   yield (r['plan'],w,case['cfg'])
 with (t/'reference_traffic.csv').open()as f:
  for r in csv.DictReader(f):
   for k in samples(r):
    j=int(r['code']);vis[k][j]+=int(r['reads']);sigs[k,j].add(families[int(r['group'])])
 for r in obs:
  for k in samples(r):
   for u in ['n','queries','distinct','depth_sum']:groups[k][u]+=int(r[u])
   groups[k]['peak']=max(groups[k]['peak'],int(r['max_distinct']))
 checks=idx(get('usage'),'plan','sample','cfg');linear=idx(get('efficiency'),'method','sample','cfg','scope');bytes0=idx(get('footprint'),'plan')
 rows=[];freqs=[];bench=[]
 for k,pop in sorted(vis.items()):
  plan,sample,cfg=k;tot=sum(pop.values());g=groups[k]
  denom=int(checks[k]['regular']);assert tot==g['queries'] and abs(tot-float(checks[k]['lookup'])*denom)<.001
  sel=sorted(pop,key=lambda v:-pop[v]);hot={f'top{d}':100*sum(pop[i]for i in sel[:d])/tot for d in [8,32,64]}
  row=dict(plan=plan,sample=sample,cfg=cfg,regular=denom,sites=len(pop),multi=sum(len(sigs[k,i])>=2 for i in pop),nine=sum(len(sigs[k,i])==9 for i in pop),traffic_multi=100*sum(pop[i]for i in pop if len(sigs[k,i])>=2)/tot,requests=tot,unique=g['distinct'],requests_per=tot/denom,unique_per=g['distinct']/denom,min_per=(g['distinct']+tot)/denom,avoided=100*(1-g['distinct']/tot),min_slots4=g['depth_sum']/denom,max_different=g['peak'],replicas=(g['peak']+3)//4,**hot)
  rows.append(row)
  for code in sel:freqs.append(dict(plan=plan,sample=sample,cfg=cfg,code=code,calls=pop[code],sources=' '.join(sorted(sigs[k,code]))))
  for legacy in ['k'+plan[1:],'kA'+plan[2:]]:
   u=pmap[k];v=pmap[legacy,sample,cfg]
   delta=float(u['saving'])-float(v['saving'])
   bench.append(dict(plan=plan,control=legacy,sample=sample,cfg=cfg,shared_B=u['responses'],control_B=v['responses'],all_B=u['packed'],all_control_B=v['packed'],shared=u['saving'],private=v['saving'],advantage=delta,ret_shared=u['retained'],ret_control=v['retained'],code_only_extra=row['unique_per'],same_predictions=linear[plan,sample,cfg,'full']['identical']))
  if plan=='uH25_28':print(k,*(round(row[z],3)for z in ['sites','multi','nine','traffic_multi','requests_per','unique_per','min_per','avoided','top32','min_slots4','max_different']))
 save('sharing',rows);save('by_code',freqs);save('matched',bench)
if __name__=='__main__':detect()
