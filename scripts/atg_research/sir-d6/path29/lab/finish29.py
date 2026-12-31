from modes29 import *
def evaluate29(save=True):
 choices=tab29('ticket');ref=tab29('select_meta');books=tab29('modes');maps={q['id']:q for q in books}
 assert len(choices)==len(ref)*len(books)==len(set((r['i'],r['frame'],r['id'])for r in choices))
 data,index=grid('select');info,profiles=main(False)
 points=[]
 for key,records in by(choices,lambda z:z['id']).items():
  policy=maps[key];n=int(key);unit=int(policy['axis']);k=int(policy['K']);ex=policy['policy']=='explicit'
  assert info[n]['method']==policy['method']
  matrix=np.stack([value(data[:,unit],u)for u in profiles[n]])
  a=np.arange(len(ref))
  which=np.array([int(s['choice'])for s in records])
  assert (which>=0).all() and (which<k).all()
  if not ex:assert (which==index[policy['method']]).all()
  assert np.max(abs(matrix[which,a]-np.array([float(q['realChoiceNominal'])for q in records])))<.001
  assert abs(float(policy['test'])-sum(float(r['ideal'])for r in records))<.01
  for s,t in zip(records,ref):
   assert all(s[p]==t[p]for p in ('i','frame','base'))
   idx=int(s['index']);assert idx==(k.bit_length()-1 if ex else 0)
   c=int(s['choice']);head=int(s['header']);use=int(s['payload'])
   if ex:
    pkt='0'if head==1 else '1'+format(c,'0'+str(idx)+'b')
    assert len(pkt)==head and ((pkt=='0' and use==int(t['base']) and use<=int(s['best'])+idx)or(pkt!='0'and int(pkt[1:],2)==c and use==int(s['best'])and use+idx<int(t['base'])))
   else:assert head==0 and use==int(s['best'])
  for i,rows in by(records,lambda r:r['i']).items():
   z=co[i];assert int(z['frames'])==len(rows)
   def total(x):return sum(int(t[x])for t in rows)
   def fp(x):return sum(float(t[x])for t in rows)
   scale=100/int(z['bits']);base=total('base');cost=total('header');best=total('best');net=base-total('payload')-cost
   v=dict(id=key,axis=unit,policy=policy['policy'],method=policy['method'],penalty=float(policy['penalty']),K=k,packed=100*k,bytes=160*k,i=i,seq=z['seq'],qp=z['qp'],cfg=z['cfg'],eligible=len(rows),base=base,best=best,bits=total('payload'),header=cost,ideal=scale*fp('ideal'),gross=scale*(base-best),fixed=scale*(base-best-total('index')),net=net*scale,padded=(base-total('payload')-8*ex*len(rows))*scale,first=scale*(int(rows[0]['base'])-int(rows[0]['payload'])-int(rows[0]['header'])),used=100*sum(int(t['header'])>1 for t in rows)/len(rows))
   points.append(v)
 cols='ideal gross fixed net padded first used'.split()
 summary=report(points,cols,'id axis policy method penalty K packed bytes'.split())
 for z in summary:
  rows=[v for v in points if v['id']==z['id']and v['cfg']==z['cfg']]
  z.update(wins=sum(float(q['net'])>0 for q in rows),wins_fixed=sum(float(q['fixed'])>0 for q in rows),wins_padded=sum(float(q['padded'])>0 for q in rows))
 for key,r in [('book_points',points),('book_summary',summary)]:
  if save:save29(key,r)
  else:assert tab29(key)==[{k:str(v)for k,v in z.items()}for z in r]
 return summary
if __name__=='__main__':
 v=evaluate29()
 for g,rows in by(v,lambda r:r['id']).items():
  print(f"{int(g):2d} {rows[0]['method']:6s}",*[round(y[x],5) for x in ('net','fixed','padded')for y in rows],*[y['wins'] for y in rows])
