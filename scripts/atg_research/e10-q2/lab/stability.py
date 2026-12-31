from metrics import *
def go():
 a=get('curves')
 outside=[x for x in a if x['scope']in ('hold','extra','later') and x['seq']not in {'Johnny','BQMall'}]
 y=cc.defaultdict(lambda:cc.defaultdict(list))
 for x in outside:
  n=x['trial'];p=x['ref']
  if '-' not in n or n.split('-')[0]not in ['S','K','V','R','Lock']:continue
  if n.split('-')[1]not in ('06','14','Pair','F'):continue
  if p not in ('Current','R-'+n.split('-')[1],'Abs-'+n.split('-')[1]):continue
  y[n,p,x['cfg']][x['seq']].append(x)
 rows0=[]
 for (n,p,c),terms in sorted(y.items()):
  assert len(terms)==5,(n,c,p,list(terms))
  avg={k:[stats.mean(float(r[k])for r in v)for v in terms.values()]for k in led.BD}
  b=avg['bd_611_pct']
  leave=[stats.mean(b[:i]+b[i+1:])for i in range(len(b))]
  rows0.append(dict(name=n,ref=p,cfg=c,seqs=len(b),windows=sum(map(len,terms.values())),**{k:stats.mean(z)for k,z in avg.items()},wins=sum(t<0 for t in b),low=min(leave),high=max(leave),worst=max(terms,key=lambda v:stats.mean(float(r['bd_611_pct'])for r in terms[v]))))
 write(tables/'outside.csv',rows0)
 for q in rows0:
  if q['ref'].startswith('R-')and q['name']!=q['ref']:log(q['name'],q['cfg'],q['wins'],*(round(q[z],5)for z in ['bd_611_pct','low','high']),q['worst'])
if __name__=='__main__':go()
