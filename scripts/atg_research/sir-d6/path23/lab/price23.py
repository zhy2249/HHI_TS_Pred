from twentythree import *
def score(name,save=True,show=True,part='select'):
 u=tab23(name+'_'+part)
 a=[z for z in tab22('outlet_'+part)if z['name']=='Split21']
 d={v['i']:v for v in a}
 rows=[]
 for q in u:
  i=q['i'];z=co[i];ref=d[i]
  if q['id']=='-1':
   assert (q['digest'],q['cost'],q['payload'])==(ref['digest'],ref['cost'],ref['payload'])
   continue
  rate=lambda k,l=None:100*(float(ref[l or k])-float(q[k]))/int(z['bits'])
  x=rate('cost');t=rate('first')
  rows.append(dict(i=i,cfg=z['cfg'],seq=z['seq'],qp=z['qp'],id=q['id'],cost=x,first=t,later=x-t,ep=rate('ep','bypass'),payload=rate('payload'),turn=100*int(q['different'])/int(q['active'])))
 s=report(rows,['cost','first','later','ep','payload','turn'],['id'])
 if show:
  for i,v in by(s,lambda r:r['id']).items():print(i,*[round(t[k],5)for k in ('cost','payload')for t in v])
 for k,y in [('summary',s),('points',rows)]:
  file=name+'_'+part+'_'+k
  if save:save23(file,y)
  else:assert tab23(file)==[{a:str(b)for a,b in r.items()}for r in y]
 return s
if __name__=='__main__':
 for a in sys.argv[1:]:score(a)
