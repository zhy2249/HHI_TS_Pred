from twentyone import *
def levels(key='lines',write=True):
 rows=tab21(key+'_raw')
 base={u['i']:u for u in tab18('paths')if u['variant']=='3'}
 names=['Exact','Soft','Direct','Both','Truth','Smooth','Old','First'] if key=='lines' else [u['tag']for u in tab21(key+'_plans')]
 out=[]
 for i,v in by(rows,lambda x:x['i']).items():
  a=base[i];r=co[i];assert r['part']=='select'and len(v)==len(names)+1
  assert a['hash']==v[0]['hash'] and a['payload']==v[0]['payload'] and abs(float(a['cost'])-float(v[0]['cost']))<1e-8
  if key=='lines':assert all(v[0][k]==v[1][k]for k in ('hash','state','payload','cost','first','ep'))
  for k,u in enumerate(v[1:]):
   assert int(u['idx'])==k
   d=lambda t:100.*(float(a[t])-float(u[t]))/int(r['bits'])
   out.append(dict(i=i,seq=r['seq'],qp=r['qp'],cfg=r['cfg'],tag=names[k],gain=d('cost'),fee=d('payload'),start=d('first'),later=d('cost')-d('first'),ep=d('ep')))
 metrics=['gain','fee','start','later','ep']
 points=report(out,metrics,['tag','seq']);overall=report(out,metrics,['tag'])
 for x in overall:
  a=[v['fee']for v in points if v['tag']==x['tag'] and v['cfg']==x['cfg']]
  x.update(lo=min(a),hi=max(a),win=sum(y>0 for y in a))
 for a,b in [('points',out),('clips',points),('summary',overall)]:
  if write:save21(key+'_'+a,b)
  else:assert tab21(key+'_'+a)==[{z:str(v)for z,v in x.items()}for x in b]
 for k,v in by(overall,lambda x:x['tag']).items():print(k,*[round(a[b],6)for a in v for b in ['gain','fee']],sum(r['win']for r in v))
 return overall
if __name__=='__main__':levels(*sys.argv[1:])
