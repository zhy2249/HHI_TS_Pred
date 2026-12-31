from models import *
from select0 import Surface
def gen():
 u=Surface('bc');y=Surface('abc')
 cheap={i for i in bi if not trail(i)}
 light=cheap&set(range(20,36))
 deck=refs();variants=cc.defaultdict(list)
 for label,surface,pool,must,cap in [('trim',u,ci,(ci,),30),('BC-short',u,ci|light,(bi,ci),30),('BC-lite',u,ci|cheap,(bi,ci),30),('BC',u,bi|ci,(bi,ci),30),('AC',y,ai|ci,(ai,ci),60),('AC-tight',y,ai|ci,(ai,ci),30),('ABC',y,ai|bi|ci,(ai,bi,ci),60),('ABC-tight',y,ai|bi|ci,(ai,bi,ci),30),('AB',y,ai|bi,(ai,bi),60),('ABC-lite',y,ai|ci|cheap,(ai,bi,ci),60)]:
  s=ci.copy()
  if cap==30 and ai&pool:s-=fixed('C26 C16')
  if label=='AB':s=bi&set(range(20,36))
  hits=surface.best(s,pool,cap=cap,need=must,depth=15 if label=='AB'else 11,beam=6)
  book=[]
  def add(m):
   key=list0(m);e=next((q for q in deck if q['keys']==key),None)
   if e is None:
    e=arm(len(deck)+1,'M%03d'%(len(deck)+1),m,role=label);deck.append(e)
   if e['id'] not in book:book.append(e['id'])
  for v in hits[:7]:add(v[3])
  for j in [1,2,3,4,6,8,10,12]:
   v=next((x for x in hits if x[4]==j),None)
   if v:add(v[3])
  variants[label]=book
 write(tables/'families.csv',[dict(family=k,trial=i)for k,b in variants.items()for i in b])
 print('pool',len(deck),flush=True)
 y0=evaluate(deck,'pool')
 for label,book in variants.items():
  a=sorted((y0[t-1]for t in book),key=lambda x:x['order'])
  for h in a[:2]:
   print(label,h['id'],h['n'],h['weight_B'],*[round(h[k])for k in ('pick_LB','pick_RA','check_LB','check_RA')],h['added'],'-',h['removed'])
if __name__=='__main__':gen()
