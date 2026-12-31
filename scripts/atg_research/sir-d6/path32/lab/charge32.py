from thirtytwo import *
def calculate(part,save=True):
 data=tab32('native_'+part)
 index={(r['i'],r['label']):r for r in data}
 names=['Warm32','Few32','Rare32']
 assert len(data)==len(index)==(40 if part=='select'else 175)
 paid=[]
 for q in data:
  i=q['i'];name=q['label']
  if name not in names:continue
  ref=index[i,'Current'];old=index[i,'Slim30'];den=int(ref['fileBits']);assert den==int(co[i]['bits'])
  assert ref['stream']==co[i]['source']and q['checked']==q['frames']
  io=int(old['bits'])-int(q['bits']);inc=int(old['payload'])-int(q['payload'])
  assert io==int(old['fileBits'])-int(q['fileBits'])
  paid.append(dict(i=i,seq=q['seq'],cfg=q['cfg'],qp=q['qp'],label=name,total=100*(den-int(q['fileBits']))/den,increment=100*io/den,core=100*inc/den,wrap=100*(io-inc)/den))
 stats=report(paid,'total increment core wrap'.split(),['label'])
 for q in stats:
  x=[r for r in paid if r['label']==q['label']and r['cfg']==q['cfg']]
  q.update(wins=sum(z['increment']>0 for z in x),ties=sum(z['increment']==0 for z in x),low=min(v['increment']for v in x),high=max(v['increment']for v in x))
 for key,v in [('fee_'+part,paid),('fee_'+part+'_summary',stats)]:
  if save:save32(key,v)
  else:assert tab32(key)==[{k:str(y)for k,y in z.items()}for z in v]
 return stats
if __name__=='__main__':
 for part in sys.argv[1:]:
  for r in calculate(part):print(part,r['cfg'],r['label'],round(r['total'],5),round(r['increment'],5),r['wins'],r['ties'],r['n'])
