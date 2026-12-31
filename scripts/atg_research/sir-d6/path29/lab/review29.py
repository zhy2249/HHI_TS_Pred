from twentynine import *
import numpy as np
def evaluate(tag='pace',save=True):
 table=tab29(tag);points=[];meta=[];base={q['i']:q for q in tab28('packed')if q['label']=='Lite28'}
 for i,rows in by(table,lambda r:r['i']).items():
  a,*v=rows;z=co[i];assert a['name']=='Lite28'and a['digest']==base[i]['digest']and a['payload']==base[i]['payload']
  assert abs(float(a['nominal'])-float(base[i]['cost']))<.001
  for r in v:
   delta=lambda k:(float(a[k])-float(r[k]))*100/int(z['bits'])
   points.append(dict(i=i,seq=z['seq'],cfg=z['cfg'],qp=z['qp'],name=r['name'],net=delta('payload'),nominal=delta('nominal'),first=delta('first'),later=delta('payload')-delta('first'),**(dict(continuous=delta('continuous'))if 'continuous' in a else {})))
 summary=report(points,('net nominal first later'+(' continuous'if 'continuous' in table[0]else '')).split(),['name'])
 for v in summary:
  t=[q for q in points if q['name']==v['name']and q['cfg']==v['cfg']]
  v.update(wins=sum(q['net']>0 for q in t),least=min(q['net']for q in t),most=max(q['net']for q in t))
 for name,rows in by(points,lambda z:z['name']).items():
  assert len(rows)==25
  if tag=='pace':
   f=work29/(name+'.act');g=work29/(name+'.real');d=np.fromfile(f,'<i2').reshape(37,2,16);q=np.fromfile(g,'<f4').reshape(37,2,16)
   assert np.array_equal(d,np.rint(q.astype(float)*np.array([32768,524288/np.log(2)]).reshape(1,2,1)).clip(0,32767))
   dim=8 if name[1]in '12' else 16
   meta.append(dict(name=name,digest=sha(f),width=dim,param=37*4*dim,extra=37*2*dim,model=23156+37*4*dim,state=16+37*2*dim,active=np.count_nonzero(d[:,1,:])))
 for k,r in [('_points',points),('_summary',summary),('_meta',meta)]:
  if not r:continue
  if save:save29(tag+k,r)
  else:assert tab29(tag+k)==[{a:str(b)for a,b in z.items()}for z in r]
 return summary
if __name__=='__main__':
 v=evaluate(sys.argv[1]if len(sys.argv)>1 else 'pace')
 for k,s in by(v,lambda z:z['name']).items():print(k,*[round(z[v],5)for v in (('net','continuous','first')if 'continuous' in s[0]else ('net','first'))for z in s],*[z['wins']for z in s])
