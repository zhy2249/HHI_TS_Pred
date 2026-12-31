from seven import *
import numpy as np
from fit7 import sources,models
def provenance():
 summary=[]
 for part in ['train','select']:
  c={q['i']:q for q in take('verify_'+part)if q['label']=='Fold16'}
  a=tab7('record_'+part)
  assert len(c)==len(a)==len({r['i']for r in a})==dict(select=25,train=77)[part]
  for z in a:
   i=z['i'];m=co[i]
   assert z['digest']==c[i]['digest'] and z['cost']==c[i]['cost'] and m['part']==part
   n=int(z['nodes']);s=w7/(i+'.sym');p0=w7/(i+'.lnk')
   assert s.stat().st_size==int(z['events'])*4 and p0.stat().st_size==28*n
   b=np.fromfile(p0,dtype=np.int32).reshape(-1,7)
   assert (b>=-1).all()and(b<np.arange(n)[:,None]).all()
   assert np.all((b[:,1]<0)|(b[:,1]>b[:,0]))
   summary.append(dict(part=part,seq=m['seq'],cfg=m['cfg'],qp=m['qp'],**z,**dict(zip(sources[:7],np.sum(b>=0,axis=0))),symbols=sha(s),links=sha(p0)))
 save7('integrity',summary)
 print(len(summary),sum(int(z['events'])for z in summary),sum(int(z['nodes'])for z in summary))
def categories():
 units={int(z['id']):z['unit']for z in read(d5/'tables/targets.csv')}
 d=defaultdict(float)
 for z in tab7('tasks7'):
  role=int(z['task']);unit=units.get(role,'EP')
  d[(z['i'],sources[int(z['src'])],models[int(z['mode'])],unit)]+=float(z['saved'])
 records=[dict(i=i,cfg=co[i]['cfg'],seq=co[i]['seq'],source=s,model=k,unit=u,gain=100*g/int(co[i]['bits']))for (i,s,k,u),g in d.items()]
 rows=report(records,['gain'],['source','model','unit']);save7('units7',rows)
 summary=tab7('roll7')
 for r in summary:
  slots=[x for x in rows if all(x[u]==r[u] for u in ('source','model','cfg'))]
  assert abs(float(r['gain'])-sum(x['gain']for x in slots))<1e-8
  if r['model']=='all':print(r['source'],r['cfg'],[(x['unit'],round(x['gain'],5))for x in sorted(slots,key=lambda x:-x['gain'])[:3]])
if __name__=='__main__':provenance();categories()
