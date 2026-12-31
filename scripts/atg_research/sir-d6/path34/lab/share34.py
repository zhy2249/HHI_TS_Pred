from thirtyfour import *
def readout(save=True):
 ref={r['i']:r for r in tab30('integer')if r['label']=='Slim30'}
 rows=tab34('share');out=[]
 for (k,f),points in by(rows,lambda v:(v['kind'],v['frac'])).items():
  assert len(points)==len(ref)
  for cfg in ('LB','RA'):
   part=[x for x in points if co[x['i']]['cfg']==cfg];pool=by(part,lambda x:co[x['i']]['seq'])
   total=lambda n:sum(int(x[n])for x in part)
   avg=lambda fun:mean(mean(100*fun(x)/int(co[x['i']]['bits'])for x in g)for g in pool.values())
   if k=='0':
    for x in points:
     q=ref[x['i']]
     assert (q['digest'],q['payload'],q['n'])==(x['digest'],x['payload'],x['n'])
   now=lambda x:next(t for t in rows if t['kind']=='0'and t['i']==x['i'])
   for v in part:assert abs((float(now(v)['cost'])-float(v['cost']))-sum(float(v[n])for n in ('coef','part','other')))<.0001
   out.append(dict(kind=k,frac=f,cfg=cfg,n=len(part),payload=avg(lambda x:int(ref[x['i']]['payload'])-int(x['payload'])),nominal=avg(lambda x:float(now(x)['cost'])-float(x['cost'])),first=avg(lambda x:float(now(x)['first'])-float(x['first'])),wins=sum(int(x['payload'])<int(ref[x['i']]['payload'])for x in part),rate=100*total('changes')/total('n'),clamps=total('reads')+total('writes'),banks=1+max(int(x['top'])for x in part),**{n:avg(lambda x:float(x[n]))for n in ('coef','part','other')}))
 if save:
  save34('share_total',out)
  for k,z in by(out,lambda x:x['kind']).items():print(k,*(f"{r['payload']:.4f}"for r in z))
 assert tab34('share_total')==[{k:str(v)for k,v in r.items()}for r in out]
if __name__=='__main__':readout()
