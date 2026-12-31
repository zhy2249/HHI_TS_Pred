from data import *
def scores(name,saveit=True):
 d={x['i']:x for x in load('cohort')}
 results=[]
 for (i,version,amp),z in by(load(name),lambda v:(v['i'],v['label'],v['scale'])).items():
  assert len(z)==38 and len({v['role']for v in z})==38
  p=d[i];n=sum(int(x['n'])for x in z);assert n==int(p['regular'])+int(p['ep'])
  w=100/int(p['bits']);items={r['key']:r['id']for r in []}
  q={k:p[k]for k in ['i','seq','cfg','qp','frames','bits']}
  h=dict(**q,label=version,scale=amp,n=n,processed=sum(int(v['valid'])for v in z),base=w*sum(float(v['base'])for v in z),extra=w*sum(float(v['bits'])for v in z))
  h['total']=h['base']+h['extra'];h['passed']=100*(n-h['processed'])/n
  for v in z:h['r'+v['role']]=w*float(v['bits'])
  h['EP']=h['r37'];h['reg']=h['extra']-h['EP'];h['amp']=sum(h['r'+str(j)]for j in range(13,17))
  # 167, split/skip and residuals
  results.append(h)
 if saveit:save(name+'_points',results)
 tab=[]
 for (tag,scale),a in by(results,lambda x:(x['label'],x['scale'])).items():
  for cfg in ('LB','RA'):
   z=[x for x in a if x['cfg']==cfg]
   if not z:continue
   p=by(z,lambda x:x['seq'])
   vals={k:mean(mean(x[k]for x in l)for l in p.values())for k in list(z[0])[11:]}
   tab.append(dict(label=tag,scale=scale,cfg=cfg,streams=len(z),sources=len(p),pos=sum(x['extra']>0 for x in z),lo=min(x['extra']for x in z),hi=max(x['extra']for x in z),**vals))
 if saveit:save(name+'_total',tab)
 for key,items in by(tab,lambda x:x['label']).items():
  pick=max(by(items,lambda x:x['scale']).values(),key=lambda v:mean(x['extra'] for x in v))
  print(key,pick[0]['scale'],*[f"{x['extra']:+.4f} (sig{x['r31']:+.4f} ep{x['EP']:+.4f}) {x['pos']}/{x['streams']}"for x in pick])
 return results,tab
if __name__=='__main__':scores(sys.argv[1])
