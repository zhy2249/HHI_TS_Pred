from twentyfour import *
def summarize(save=True):
 rows=tab24('probe')
 assert len(rows)==25*23
 ref={v['i']:v for v in tab23('cross_select')if v['base']=='0' and v['id']=='42' and v['mean']==v['pack']=='1'}
 summary=[];points=[]
 for i,u in by(rows,lambda v:v['i']).items():
  a=ref[i];x=co[i]
  assert x['part']=='select' and a['digest']==u[0]['digest'] and u[0]['payload']==a['payload']
  for r in u:
   loss=lambda k:(float(r[k])-float(a[k]))*100/int(x['bits'])
   item=dict(i=i,seq=x['seq'],cfg=x['cfg'],qp=x['qp'],id=r['id'],mask=r['mask'],mode=r['mode'],cost=loss('cost'),payload=loss('payload'),first=loss('first'),ep=loss('ep'),moved=100*int(r['moved'])/(int(x['regular'])+int(x['ep'])))
   assert int(r['n'])==int(x['regular'])
   for k in 'row grade band reg deposit diff'.split():item[k]=100*int(r[k])/int(r['n'])
   points.append(item)
 summary=report(points,'cost payload first ep moved row grade band reg deposit diff'.split(),['id','mask','mode'])
 if save:
  save24('probe_points',points);save24('probe_summary',summary)
  for k,v in by(summary,lambda r:r['id']).items():
   print(k,v[0]['mode'],v[0]['mask'],*[round(q[t],5)for t in ['cost','payload']for q in v],round(v[0]['moved'],1))
 else:
  for k,u in [('probe_points',points),('probe_summary',summary)]:
   assert tab24(k)==[{x:str(y)for x,y in r.items()}for r in u]
if __name__=='__main__':summarize()
