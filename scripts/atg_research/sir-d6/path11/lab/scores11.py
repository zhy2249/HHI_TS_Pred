from eleven import *
def sum11(key,ids,terms,part='select',comp='total',write=True):
 out=[]
 for v in tab11(key):
  z=co[v['i']];assert z['part']==part
  out.append(dict(**v,seq=z['seq'],cfg=z['cfg'],qp=z['qp']))
 agg=report(out,terms,ids);clip=report(out,terms,ids+['seq'])
 for r in agg:
  rows=[s for s in out if all(s[i]==r[i]for i in ids+['cfg'])]
  h=[s[comp]for s in clip if all(s[i]==r[i]for i in ids+['cfg'])]
  assert len(h)==r['clips']and len(rows)==r['n']
  r.update(wins=sum(float(u[comp])>0 for u in rows),min_clip=min(h),max_clip=max(h),positive=sum(p>0 for p in h))
 if write:save11(key+'_score',agg);save11(key+'_clips',clip)
 else:
  for p,s in [(agg,'_score'),(clip,'_clips')]:assert tab11(key+s)==[{a:str(b)for a,b in q.items()}for q in p]
 return agg
def compact(a,key,terms):
 for k,v in by(a,lambda r:r[key]).items():print(k,' '.join(' '.join([t['cfg']]+[str(round(t[j],5))for j in terms]+[str(t['positive'])])for t in v))
if __name__=='__main__':
 k=sys.argv[1];a=sum11(k,['z'],'regular level ep first total'.split())
 compact(a,'z',['total'])
