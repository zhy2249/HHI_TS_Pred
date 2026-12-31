from twenty import *
from encode20 import guard
names={'-3':'Wave18','-2':'NoZ','-1':'R_full','10':'whole_12_B','18':'bias_40_A'}
def verify(write=True):
 guard();pts=[]
 for key in ('select','check'):
  base={r['i']:r for r in (tab18('bvi_bits')if key=='check'else tab18('verified_select'))if r['label']=='Wave18'}
  data=tab20('confirm_'+key)
  assert len(data)==len(base)*5 and set(q['i']for q in data)==set(base)
  candidates={(r['i'],r['id']):r for r in tab20('realloc_raw')if r['id'] in ['10','18']}
  candidates.update({(r['i'],('-1'if r['id']=='15'else '-2')):r for r in tab20('recover')if r['id']in ['15','-1']})
  for i,s in by(data,lambda r:r['i']).items():
   b=co[i];ref=base[i];assert b['part']==key
   r={q['id']:q for q in s};assert set(r)==set(names)
   a=r['-3'];den=int(b['bits'])
   assert a['digest']==ref['rowhash'if key=='check'else'digest']
   assert abs(float(a['cost'])-float(ref['nominal'if key=='check'else'cost']))<1.e-6
   if key=='check':assert a['payload']==ref['payload']
   for c,v in r.items():
    if c=='-3':continue
    if key=='select':
     old=candidates[i,c];assert old['digest']==v['digest']and old['payload']==v['payload']
    d=lambda k:100*(float(v[k])-float(a[k]))/den
    pts.append(dict(part=key,i=i,seq=b['seq'],qp=b['qp'],cfg=b['cfg'],model=names[c],loss=d('cost'),fee=d('payload'),first=d('first'),later=d('cost')-d('first'),ep=d('ep'),change=int(v['payload'])-int(a['payload'])))
 cols=['loss','fee','first','later','ep']
 summary=report(pts,cols,['part','model'])
 clips=report(pts,cols,['part','model','seq'])
 k0={}
 for x in summary:
  k=x['part'],x['cfg'];k0.setdefault(k,{})[x['model']]=x['fee']
 for x in summary:
  k=x['part'],x['cfg'];z=[r['fee']for r in clips if (r['part'],r['cfg'],r['model'])==(*k,x['model'])]
  x.update(restored=100*(1-x['fee']/k0[k]['NoZ']),low=min(z),high=max(z),wins=sum(u<0 for u in z))
  print(*[x[j]for j in ('part','cfg','model')],*[round(x[j],5)for j in ('fee','low','high','restored')])
 for k,v in [('summary',summary),('clips',clips),('points',pts)]:
  if write:save20('final_'+k,v)
  else:assert tab20('final_'+k)==[{a:str(b)for a,b in q.items()}for q in v]
 return summary
if __name__=='__main__':verify('check'not in sys.argv)
