from shared import *
assert stage==pub
t=table('timings');rec=table('native')
assert len(t)==8096 and len(rec)==12
p=by(table('points'),'group','mask','case')
z=by(table('overview'),'task','mask')
assert len(z)==130
verified=set()
sha_dec=sha(root/"bin/DecoderApp")
for r in t:
 g=r['group'];v=r['mask'];key=r['case'];m0=max(0,int(v))
 q=p[g,str(m0),key]
 assert r['stream']==q['stream']and r['verified']==cat[key]['frames']and r['status']=='0'
 if m0:
  assert r['binary']==sha_dec and q['code']==hex(identity(int(g),m0))
  verified.add((g,v,key))
assert len(verified)==16*130
assert sum(int(cat[k]['frames'])for g,x,k in verified)==67600
assert len(table('clock_points'))==(130+15)*16
assert len(table('training'))==60 and sum(int(v['fit'])for v in table('training')if v['kind']=='-1'and v['cfg']=='all')==6341704
checks=table('single_check');series=table('single_times')
assert len(checks)==5 and len(series)==100
for q in checks:
 g=int(q['group'])
 data=[r for r in series if r['group']==str(g)]
 assert len(data)==20 and all(r['status']=='0'and r['verified']==cat[q['case']]['frames']for r in data)
 for v in data:
  assert v['stream']==p[str(g),str(max(0,int(v['mask']))),v['case']]['stream']
 r=max((r for r in table('clock_points')if r['group']==str(g) and int(r['mask'])==mx(g)),key=lambda x:float(x['ratio']))
 assert r['case']==q['case']and r['ratio']==q['main']
from zipfile import ZipFile
with ZipFile(pub/'NX-R1.xlsx')as x:
 assert not x.testzip()
doc=' '.join((report/f'sheet{j}.txt').read_text()for j in range(1,10))
for i,g in enumerate(order,2):
 s=(report/f'sheet{i}.txt').read_text()
 for m0 in [*bits(g),*short(g)]:
  for k in (*earnings(g,m0),*ms(g,m0)):assert k in s,(g,m0,k)
 for m0 in bits(g):
  for k in delta(g,m0):assert k in s,(g,m0,k)
assert not '待测'in doc
print('Complete',len(verified),'tested cases',len(t),'timing calls',sum(int(a['verified']) for a in t),'decoded frames',max(int(a['kib'])for a in t),'peak KiB')
for g in order:
 print(g,earnings(g,mx(g)),ms(g,mx(g)),ms(g,mx(g),'vs_fallback'),ms(g,mx(g),'worst_pct'))

