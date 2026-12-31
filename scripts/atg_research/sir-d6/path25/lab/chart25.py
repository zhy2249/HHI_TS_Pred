from twentyfive import *
def roll(save=True):
 pts=[];data=[];step=[]
 for part in ['train','select']:
  for key,g in by(tab25('entry_'+part),lambda z:z['k']).items():
   n=lambda h:sum(int(v[h])for v in g)
   assert n('previous')==n('id')==n('raw')==n('first')==0
   assert sum(n('q'+str(j))for j in range(8))==0
   step.append(dict(part=part,k=key,n=n('n'),change=100*n('sum')/n('n'),both=100*n('contrast')/n('n'),transition=100*n('any')/n('n'),**{'flip'+str(i):100*n('d'+str(i))/n('n')for i in range(8)}))
  records=tab25('phase_address_'+part);base={u['i']:u for u in records if u['mode']=='0'}
  for q in tab25("sample_"+part):assert q['digest']==base[q['i']]['digest']
  for u in records:
   if u['mode']=='0':continue
   i=u['i'];v=co[i];r=base[i]
   loss=lambda k:(float(u[k])-float(r[k]))*100/int(v['bits'])
   if u['mask']=='255':assert r['digest']==u['digest']
   pts.append(dict(i=i,seq=v['seq'],cfg=v['cfg'],qp=v['qp'],mode=u['mode'],mask=u['mask'],cost=loss('cost'),payload=loss('payload'),first=loss('first'),inside=sum(loss('k'+str(t))for t in range(2,8)),outside=loss('cost')-sum(loss('k'+str(t))for t in range(2,8))))
 data=report(pts,'cost payload first inside outside'.split(),['mode','mask'])
 if save:
  for (k,m),a in by(data,lambda r:(r['mode'],r['mask'])).items():print(k,m,*[round(v[t],5)for t in ('cost','payload')for v in a])
 for key,q in [('differences',step),('isolated',data),('addr_points',pts)]:
  if save:save25(key,q)
  else:assert tab25(key)==[{k:str(x)for k,x in r.items()}for r in q]
if __name__=='__main__':roll()
