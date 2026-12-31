from estimate import *
# Extra controls prompted by development loss, before the 64 evaluation points are priced.
def add(g,pin):
 opts={
 5:[('Rich',8,8,2,'full',8,165),('Half',8,6,2,'fast',8,165),('Six',6,6,2,'fast',8,165),('Free',8,8,2,'local',8,165),('W4',8,8,2,'fast',4,165)],
 4:[('Rich',18,18,2,'full',8,165),('Half',18,14,2,'fast',8,165),('Six',14,14,2,'fast',8,165),('Free',18,18,2,'local',8,165),('W4',18,18,2,'fast',4,165)],
 2:[('Smooth',30,30,2,'fast',4,425),('Free',24,24,2,'local',4,195)],
 3:[('Smooth',22,22,2,'fast',4,425),('Free',22,22,2,'local',4,185)],
 6:[('Bound',46,46,5,'fast',4,170),('Limit',56,56,5,'fast',4,165),('History',46,46,5,'full',4,170),('Max',64,64,5,'fast',4,170)]}
 out=[]
 for name,n,cap,policy,field,bits,smooth in opts[g]:
  seed=fit(g,name,n,cap,policy,field,smooth,0,bits,'select',stride=(6 if g in [5,6]else 4),rounds=3,pin=pin)
  out.append(fit(g,name,n,cap,policy,field,smooth,0,bits,'dev',seed=seed['name'],pin=pin))
 if g in (5,4):
  f,cap,bits,v=model(f'N{g}_select_Wide')
  for label,policy in [('WEqual',0),('WMask',1),('WPrivate',-1)]:
   seed=f'N{g}_select_Wide'if label!='WPrivate' else f'N{g}_disjoint'
   out.append(fit(g,label,len(v),cap,policy,'fast',165,0,8,'dev',seed=seed,pin=pin))
 base0=get(f'dev{g}')
 write(tables/f'dev{g}.csv',[x for x in base0 if x['variant']not in [t['variant']for t in out]]+out);evaluate(g,'dev')
def all0():
 def runner(v0,i):
  for g in v0:add(g,i)
 with cf.ThreadPoolExecutor(2)as th:
  a=th.submit(runner,[5,2,3],0)
  b=th.submit(runner,[4,6],4)
  a.result();b.result()
if __name__=='__main__':all0()
