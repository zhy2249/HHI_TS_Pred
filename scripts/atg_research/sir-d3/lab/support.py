from structure import *
def run():
 obs=by(get('observed'),lambda x:(int(x['group']),int(x['slot'])))
 ranks=np.array([q['levels'] for q in SP.values()])
 # A q-dim linear map is constant on pairs whose difference is in its kernel.
 kernel=(C[:2825]==0).astype(np.int64)
 side=np.array([q['support'].bit_count()for q in SP.values()])
 pen=np.array([q['ops'] for q in SP.values()])
 ranges=np.array([[i for i in range(64)] for j in range(64)])^np.arange(64)[:,None]
 rows=[];mr=[]
 for name in [old,'cX14','cY11']:
  bank=read_d2(name,core)
  for (g,j),y in bank.items():
   y=np.asarray(y,int)
   h=np.array([float(v['weight'])for v in obs[g,j]]).reshape(64,4)
   n=np.array([int(v['records'])for v in obs[g,j]]).reshape(64,4)
   assert all(int(v['address'])==l//4 and int(v['source'])==l%4 for l,v in enumerate(obs[g,j]))
   diff=(y[:,None]!=y[None,:]);r0={}
   for mode,v in [('fit',n[:,0]>0),('all',n.sum(axis=1)>0),('eval',n[:,2:].sum(axis=1)>0)]:
    delta=np.bincount(ranges[diff&v[:,None]&v[None,:]],minlength=64)>0
    good=np.flatnonzero(np.all(kernel[:,delta]==0,axis=1))
    best=good[(ranks[good]*256+pen[good]*10+side[good]).argmin()]
    r0[mode+'_rank']=lg(ranks[best]);r0[mode+'_seen']=v.sum()
    if mode=='fit':
     pred={}
     for k in np.flatnonzero(v):pred[C[best,k]]=y[k]
     missing=wrong=0
     for k in range(64):
      key=C[best,k];cnt=n[k,2:].sum()
      if key not in pred:missing+=cnt
      elif pred[key]!=y[k]:wrong+=cnt
     r0.update(probe=best,conflicts=wrong,no_value=missing,queries=n[:,2:].sum())
   rows.append(dict(model=name,group=g,slot=j,**r0))
  for f0 in ['N07','N02','pair']:
   arr=[q for q in rows if q['model']==name and (f0=='pair'or families[q['group']]==f0)]
   h0=dict(model=name,part=f0,slots=len(arr))
   for stage in ['fit','all','eval']:
    h0[stage+'_mean']=mean([float(q[stage+'_seen'])for q in arr])
    h0[stage+'_full']=sum(q[stage+'_rank']==6 for q in arr)
    h0[stage+'_slots']=sum(1<<q[stage+'_rank']for q in arr)
   for key in ['queries','conflicts','no_value']:h0[key]=sum(q[key]for q in arr)
   mr.append(h0)
 save('support',mr);save('support_slots',rows)
if __name__=='__main__':run()
