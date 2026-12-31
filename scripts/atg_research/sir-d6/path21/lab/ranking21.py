from twentyone import *
def rank(write=True):
 rows=[]
 for q in tab21('controls'):
  k=q['tag'];v=[r for r in tab21('shared_summary')if r['tag']==k]
  a,b=sorted(v,key=lambda x:x['cfg']);assert a['cfg']=='LB'and b['cfg']=='RA'
  pair=[float(x['fee'])for x in [a,b]];test=[float(x['low'])for x in [a,b]]
  grade=.5*min(pair)+.25*sum(pair)
  rows.append(dict(idx=q['idx'],tag=k,kind=q['kind'],mode=q['feature'],form=q['form'],fixed=q['fixed'],lb=pair[0],ra=pair[1],lower=min(test),wins=sum(int(x['wins'])for x in [a,b]),score=grade))
 if write:save21('order',rows)
 else:assert tab21('order')==[{a:str(b)for a,b in x.items()}for x in rows]
 for k,r in by(rows,lambda x:x['kind']).items():
  for u in sorted(r,key=lambda q:-q['score'])[:2]:
   print(u['idx'],u['tag'],*[round(u[h],6)for h in ('lb','ra','lower')],u['wins'])
 return rows
if __name__=='__main__':rank()
