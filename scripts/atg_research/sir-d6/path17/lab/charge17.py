from seventeen import *
import numpy as np
def ablation():
 refs={v['i']:v for v in tab16('trial') if v['engine']=='384'and v['model']=='Z4_71'}
 raw=tab17('ablation')
 assert len(raw)==375
 out=[]
 for r in raw:
  i=r['i'];v=co[i];u=refs[i];assert v['part']=='select'
  if r['id']=='0':assert r['hash']==u['digest']and abs(float(r['cost'])-float(u['bits']))<1e-7
  origin=next(s for s in raw if s['id']=='0'and s['i']==i)
  d=lambda k:100.*(float(r[k])-float(origin[k]))/int(v['bits'])
  a=d('cost');w=d('first');ep=d('ep')
  out.append(dict(i=i,id=int(r['id']),cfg=v['cfg'],seq=v['seq'],qp=v['qp'],loss=a,first=w,later=a-w,ep=ep,regular=a-ep))
 roll=report(out,['loss','first','later','ep','regular'],['id'])
 save17('ablated',roll);save17('ablated_points',out)
 for k,q in by(roll,lambda x:x['id']).items():print(k,*[round(x[key],5)for key in ['loss','ep']for x in q])
if __name__=='__main__':ablation()
