from nineteen import *
def eval19(key,save=True):
 rr=tab19(key)
 active={v['i']:v for v in tab18('paths')if v['variant']=='3'}
 assert set(v['i']for v in rr)==set(active)
 outputs=[]
 for v in rr:
  i=v['i'];b=co[i];assert b['part']=='select'
  anchor=active[i];n=float(v['n']);den=int(b['bits'])
  if v['code']=='0':assert anchor['hash']==v['hash'] and anchor['payload']==v['payload']and abs(float(anchor['cost'])-float(v['cost']))<1.e-6
  d=lambda k:(float(v[k])-float(anchor[k]))*100/den
  outputs.append(dict(i=i,cfg=b['cfg'],seq=b['seq'],qp=b['qp'],code=int(v['code']),act=float(v['acted'])*100/n,inside=float(v['inside'])*100/n,skip=float(v['saved'])*100/n,loss=d('cost'),fee=d('payload'),first=d('first'),ep=d('ep')))
 fields=['act','inside','skip','loss','fee','first','ep']
 agg=report(outputs,fields,['code'])
 tags=['points','clips','average']
 for t,q in zip(tags,[outputs,report(outputs,fields,['code','seq']),agg]):
  if save:save19(key+'_'+t,q)
  else:assert tab19(key+'_'+t)==[{x:str(y)for x,y in l.items()}for l in q]
 for k,rows in by(agg,lambda x:x['code']).items():
  print(k,*['%.4f'%d[f]for d in sorted(rows,key=lambda r:r['cfg'])for f in ['act','skip','loss','fee']])
 return agg
if __name__=='__main__':
 for k in sys.argv[1:]:eval19(k)
