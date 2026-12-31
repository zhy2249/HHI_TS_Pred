from cofit20 import *
def rate(key='realloc',save=True):
 inp=tab20(key+'_raw')
 base={r['i']:r for r in tab18('paths')if r['variant']=='3'}
 meta=tab20(key);raw=np.fromfile(work20/(key+'.bin'),'i1').reshape(-1,354,64)
 points=[];scores=[]
 assert len(raw)==len(meta)
 tags={v['key']:v for v in tab20('plans')}
 for k,ls in by(inp,lambda v:int(v['id'])).items():
  assert len(ls)==len(base)==25 and set(v['i']for v in ls)==set(base)
  if k<0 or meta[k]['label']=='full_A':
   assert all(base[v['i']]['hash']==v['digest']and base[v['i']]['payload']==v['payload']for v in ls)
   if k<0:continue
  code=meta[k];name=code['label']
  assert str(k)==code['idx'] and code['digest']==hashlib.sha256(raw[k].tobytes()).hexdigest()
  for i,t in enumerate(spec):
   a=raw[k,i].astype(int);assert np.array_equal(a,a[np.arange(64)&int(t['mask'])])
   if int(t['bits'])==4:
    p=int(t['step']);assert np.ptp(a)<=15*p and not np.any((a-a[0])%p)
  q=[]
  for v in ls:
   i=v['i'];b=base[i];c=co[i];assert c['part']=='select'
   cost=lambda t:100.*(float(v[t])-float(b[t]))/int(c['bits'])
   q.append(dict(i=i,seq=c['seq'],cfg=c['cfg'],qp=c['qp'],label=name,nominal=cost('cost'),fee=cost('payload'),ep=cost('ep'),first=cost('first'),changed=100*int(v['row'])/int(c['regular'])))
  points.extend(q)
  a=report(q,['nominal','fee','first','ep','changed'],[])
  item=dict(label=name,idx=k,bytes=code['size'],tables=code['tables'],test_pct=100*int(code['tests'])/4111032767,lookup_pct=100*int(code['lookups'])/766161240)
  for v in a:
   for t in ('nominal','fee','first','ep','changed'):item[v['cfg']+'_'+t]=v[t]
  scores.append(item)
 for tag,out in [('points',points),('scores',scores),('clips',report(points,['nominal','fee','first','ep','changed'],['seq','label']))]:
  if save:save20(key+'_'+tag,out)
  else:assert tab20(key+'_'+tag)==[{a:str(b)for a,b in u.items()}for u in out]
 for q in scores:print(q['label'],q['bytes'],q['tables'],round(q['test_pct'],2),*[round(q[k],5)for k in ('LB_fee','RA_fee')])
 return scores
if __name__=='__main__':rate(*sys.argv[1:])
