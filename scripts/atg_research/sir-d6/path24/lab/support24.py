from twentyfour import *
def summarize(save=True):
 a=tab24('post_summary')
 hi=[0,1,2,3,4,5,6,7,8,12,13,17,18,27,28,29,30,32,33]
 views=[q for q in a if int(q['id'])in hi]
 rows=[]
 for r in views:
  name={'-1':'Pulse23','2':'Axis24','7':'Fold24','10':'Band24','18':'Joint24'}[r['f']]
  idx=int(r['idx']);flag=int(r['off'])
  variant='zero'if idx==-1 else 'noEntry'if flag==1 else 'noScale'if flag==2 else ('short'if idx<2 else 'wide')+('/16'if idx%2==0 else '/32')
  rows.append(dict(name=name,part=variant,**r))
 n=[]
 for cfg in ('LB','RA','all'):
  for role in ['0','1','2','all']:
   b=[r for r in tab24('counts')if cfg in (co[r['i']]['cfg'],'all')and role in (r['group'],'all')]
   total=sum(int(r['n'])for r in b)
   k=lambda upper:100*sum(int(r['n'])for r in b if int(r['s'])<=upper)/total
   n.append(dict(cfg=cfg,role=role,n=total,exact=k(0),le5=k(5),le15=k(15),le31=k(31),le63=k(63),le127=k(127)))
 for title,z in [('effects',rows),('scores',n)]:
  if save:save24(title,z)
  else:assert tab24(title)==[{k:str(v)for k,v in r.items()}for r in z]
if __name__=='__main__':summarize()
