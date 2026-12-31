from scope import *
import numpy as np
data=[];pilot=root/'pilot_before'
for x in read('samples')+read('test_trace'):
 k=x['case'];p0=pilot/'traces'/k/'split.dat'
 a=np.memmap(p0,dtype='u1',mode='r').reshape(-1,228)
 t=traces/k/'split.dat'
 assert sha(t)==x['trace']
 b=np.memmap(t,dtype='u1',mode='r').reshape(-1,228)
 assert np.array_equal(a[:,:132],b[:,:132])and np.array_equal(a[:,164:],b[:,164:])
 diff=np.any(a[:,132:164]!=b[:,132:164],axis=1)&(a[:,4]<10)
 assert np.all(a[diff,4]<10)
 assert np.all(a[diff,132:164]==0)
 data.append(dict(case=k,role=x['role'],cfg=x['cfg'],sampled_sf=int(np.sum(a[:,4]<10)),changed=int(diff.sum()),non_F='identical'))
write(tables/'fix.csv',data)
for z in ('fit','dev','test'):
 seg=[q for q in data if q['role']==z];print(z,sum(q['sampled_sf']for q in seg),sum(q['changed']for q in seg))
for b,m in jobs():
 if m&1:continue
 for t in ['h','t']:
  name0=f'{t}{b}_{m}.json';shutil.copy2(pilot/'models'/name0,models/name0)
log('prior only for unchanged inputs')

