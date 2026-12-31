from five import *
def summarize(save=True):
 data=take('context_probes');src=take('context_sources');states=take('context_states')
 kinds=['原始更新','双窗 1/4','双窗 1','快窗 1','慢窗 1','双窗 −1/4']
 assert len(data)==8*6*38 and len(src)==8 and len(states)==48
 assert {x['app']for x in src}=={src[0]['app']}
 assert sum(int(x['gap'])for x in states)==0
 known={(x['i'],x['width']):x for x in take('match_select')};points=[];tasks=[]
 expected={z['i']:z for z in take('branch_select_points')if z['mode']=='3_0' and z['width']=='8'}
 for record in src:
  i=record['i'];z=co[i];assert z['part']=='select' and record['src']==z['source'] and z['frames']==record['frames']
  d=by([row for row in data if row['i']==i],lambda t:t['lane'])
  assert len(d)==6;original=d['0']
  assert all(z['hash']==known[i,'8']['identity']for z in original)
  den=int(z['bits'])
  assert abs(sum(float(x['raw'])-float(x['bits'])for x in original)*100/den-float(expected[i]['total']))<1.e-7
  for k,ls in d.items():
   assert len(ls)==38 and len({x['hash']for x in ls})==1
   meta,=[x for x in states if x['i']==i and x['lane']==k]
   s=lambda col:sum(float(x[col]) for x in ls)
   ref=lambda col:sum(float(x[col]) for x in original)
   point={f:z[f]for f in ('i','seq','cfg','qp','frames','regular','ep','bits')}
   assert int(meta['seen'])==int(z['regular'])
   assert s('n')==int(z['regular'])+int(z['ep'])
   point.update(lane=k,name=kinds[int(k)],gain=(ref('bits')-s('bits'))*100/den,raw=(ref('raw')-s('raw'))*100/den,host=(ref('host')-s('host'))*100/den,changed=100*s('changed')/s('n'),clip=50*int(meta['clipped'])/int(z['regular']),updates=50*int(meta['adjusted'])/int(z['regular']))
   points.append(point)
   for u,v in zip(original,ls):
    assert u['n']==v['n']and u['role']==v['role']
    tasks.append(dict(seq=z['seq'],cfg=z['cfg'],lane=k,name=kinds[int(k)],role=u['role'],extra=100*(float(u['bits'])-float(v['bits']))/den))
 q=report(points,['gain','raw','host','changed','clip','updates'],['lane','name'])
 for v in q:
  r=[x['gain']for x in points if x['cfg']==v['cfg']and x['lane']==v['lane']]
  assert len(r)==4 and v['clips']==4
  v.update(wins=sum(u>0 for u in r),worst=min(r),best=max(r))
 roll=report(tasks,['extra'],['lane','name','role'])
 if save:
  export('context_points',points);export('context_by_task',roll);export('context_summary',q)
 else:
  for a,b in zip(q,take('context_summary'),strict=True):
   assert a['name']==b['name']and a['cfg']==b['cfg']and abs(float(b['gain'])-a['gain'])<1.e-8
 print('BVI contexts',sum(int(x['frames'])for x in src),sum(int(x['events'])for x in src),sum(int(x['seen'])for x in states if x['lane']=='0'))
 for v in q:
  if v['lane']!='0':print(v['cfg'],v['name'],*[round(v[n],6)for n in ('raw','host','gain','wins','changed','clip')])
if __name__=='__main__':summarize()
