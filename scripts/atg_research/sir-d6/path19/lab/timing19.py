from nineteen import *
from statistics import median
def calc(name='timing',save=True):
 a=tab19(name);base={(x['i'],x['code']):x['hash'] for x in tab19('preserve')}
 assert len(a)==6*(25+6*8)and len(set((x['i'],x['code'],x['cycle'])for x in a))==len(a)
 assert all(x['core']=='2'and co[x['i']]['part']=='select'for x in a)
 bad=[(x['i'],x['code'])for x in a if base[x['i'],x['code']]!=x['hash']]
 assert not bad,bad[:10]
 pts=[]
 for i,v in by(a,lambda x:x['i']).items():
  b=co[i];z=by([x for x in v if x['cycle']!='0'],lambda x:x['code'])
  if not z:continue
  assert len(z)==6
  ref=median(float(x['ns'])for x in z['0'])
  for k,ls in z.items():
   assert sorted(u['order']for u in ls)==list('012345')
   t=[float(x['ns'])for x in ls];q=[float(x['ns'])for x in z['0']]
   assert [x['cycle']for x in ls]==[x['cycle']for x in z['0']]
   loo=[100.*median(t[:j]+t[j+1:])/median(q[:j]+q[j+1:]) for j in range(6)]
   pts.append(dict(i=i,cfg=b['cfg'],seq=b['seq'],qp=b['qp'],code=k,ns=median(t),base=ref,pct=100*median(t)/ref,lower=min(loo),upper=max(loo),wins=sum(l<r for l,r in zip(t,q))))
 table=[]
 for k,v in by(pts,lambda x:x['code']).items():
  for c in ('LB','RA','both'):
   sub=[q for q in v if q['cfg']==c or c=='both']
   table.append(dict(code=k,cfg=c,n=len(sub),**{f:mean(q[f]for q in sub)for f in ('ns','base','pct','lower','upper')},wins=sum(q['wins']for q in sub)))
   if c=='both':print(k,*[round(table[-1][u],3)for u in ['ns','pct','lower','upper','wins']])
 for t,r in [('points',pts),('summary',table)]:
  if save:save19(name+'_'+t,r)
  else:assert tab19(name+'_'+t)==[{k:str(v)for k,v in z.items()}for z in r]
 return table
if __name__=='__main__':calc(*sys.argv[1:])
