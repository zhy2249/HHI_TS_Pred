from eighteen import *
import numpy as np
def score(key='first'):
 info=tab18(key)
 ref={u['i']:u for u in tab17('active_17a16') if u['arm']=='19'}
 src={u['i']:u for u in info if u['key']=='ref'}
 assert len(src)==len(ref)==25 and set(src)==set(ref)
 for i,u in src.items():
  assert all(u[k]==ref[i][k] for k in ('hash','payload'))and abs(float(ref[i]['cost'])-float(u['cost']))<1e-5
 out=[]
 for r in info:
  i=r['i'];v=co[i];assert v['part']=='select'
  d=lambda k:100.*(float(r[k])-float(src[i][k]))/int(v['bits'])
  a=d('cost');w=d('first');ep=d('ep')
  out.append(dict(i=i,key=r['key'],cfg=v['cfg'],seq=v['seq'],qp=v['qp'],loss=a,byte=d('payload'),first=w,later=a-w,ep=ep,regular=a-ep))
 cols=['loss','byte','first','later','ep','regular']
 seq=report(out,cols,['key','seq']);roll=report(out,cols,['key'])
 for u in roll:
  c=[w['byte']for w in seq if (w['cfg'],w['key'])==(u['cfg'],u['key'])];assert len(c)==4
  u['low']=min(c);u['high']=max(c)
 save18(key+'_avg',roll);save18(key+'_points',out);save18(key+'_clips',seq)
 for k,q in by(roll,lambda x:x['key']).items():print(k,*['%.5f'%v[c] for v in sorted(q,key=lambda v:v['cfg'])for c in ('loss','byte')])
if __name__=='__main__':
 for k in sys.argv[1:]:score(k)
