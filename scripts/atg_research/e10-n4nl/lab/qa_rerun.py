from aggregate import *
def output():
 c=load('results')
 pair=uniq(load('direct'),'id','base','cfg')
 ok=0
 for x in c:
  key=x['id'],x['cfg']
  assert all(float(x[met])==float(pair[key[0],'Current',key[1]][met])for met in metrics)
  ok+=1
 assert ok==576
 a=load('timer');assert len(a)==1152 and len({r['case']for r in a})==16
 prefix=load('prefix');assert len(prefix)==576
 assert len({(q['method'],q['cfg']) for q in prefix})==576
 for q in prefix:
  assert int(q['n'])==3 and q['status']=='0'
 for x in load('native'):
  assert x['reference']==x['recon']
 assert {(p['task'],p['cfg'])for p in load('native')}=={(str(k),c)for k in tasks for c in cfgs}
 nums=load('catalog');assert len(set(q['id']for q in nums))==288 and len(set(q['SPS'] for q in nums))==288
 assert len({q['mode']for q in nums})==288
 assert all(int(q['mode'])%100==int(q['SPS'],16)%256 for q in nums)
 src0=p/'e10-ma1/tables/capacity.csv';src1=d/'results/atg_e10_mixed/ma1_cross/groups.csv'
 regs0={q['run']:q for q in rows(src0)}
 regs1=next(q for q in rows(src1)if q['arm']=='Merge' and q['model']=='3')
 prev=[]
 for t in tasks:
  tag=group3[t];r0=regs0.get(tag)
  cnt=regs1['tables'] if t==6 else r0['eligible_tables'];n=regs1['weights_B'] if t==6 else r0['table_B']
  prev.append(dict(task=t,method=tag,tables=cnt,weights=n))
 write(tables/'g3_model.csv',prev)
 for t in tasks:
  assert sum(x['role']=='完全实验'and x['id'].startswith(f'N{t}-')for x in nums)==1
 print('catalog, identities, reconstruction, timing, summary and reference checks OK')
if __name__=='__main__':output()
