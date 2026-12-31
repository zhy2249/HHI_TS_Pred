"""Run from an unpacked directory. Standard-library Python 3.10+, no video inputs."""
import csv,sys,json,hashlib,zipfile,tempfile,statistics,collections,os
from pathlib import Path
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base/'lab'))
from params import *
import export,compact,bd
if not __debug__:raise SystemExit('Use Python without -O')
def eq(x,y):assert abs(float(x)-float(y))<1.e-8,(x,y)
for line in (base/'SHA256SUMS').read_text().splitlines():
 sig,key=line.split('  ',1);assert sig==sha(base/key),key
for row in read('programs'):
 if row['role']=='source':
  file=base/row['name'];assert sha(file)==row['sha256']
  with zipfile.ZipFile(file)as q:
   assert not q.testzip()and all(f.startswith('source/')for f in q.namelist())
   for f in read('changes'):
    if f['release']==row['version']:assert hashlib.sha256(q.read(f['path'])).hexdigest()==f['digest']
zz=rd(meta/'frozen.json')
for k,s in zz['model'].items():assert sha(models/k)==s
assert len(zz['model'])==384 and sha(tables/'samples.csv')==zz['samples']
for k,v in zz['learner'].items():assert sha(lab/k)==v
with tempfile.TemporaryDirectory()as temp:
 tmp=Path(temp)
 export.cm=tmp;export.tables=tmp;export.meta=tmp
 shutil.copy2(tables/'samples.csv',tmp/'samples.csv')
 export.export()
 for n0 in ['banks','catalog_models','candidates']:
  assert sha(tables/(n0+'.csv'))==sha(tmp/(n0+'.csv'))
 assert sha(tmp/'N1Models.inl')==zz['bank']
 with zipfile.ZipFile(base/'N1-V3-source.zip')as zip0:assert zip0.read('source/Lib/CommonLib/N1Models.inl')==(tmp/'N1Models.inl').read_bytes()
 # Check the exact weights and address expressions of the two compact releases.
 for i in (43,63):
  scores=[];addresses=[]
  for j in range(4):
   _,t=export.bank(i,j)
   for q in t['rules']:
    a=' | '.join(f'(unsigned(x[{idx}]<={th})<<{l})'for l,(idx,th)in enumerate(zip(q['fields'],q['thresholds'])))
    addresses.append(f'lut[{len(scores)}]['+a+']')
    scores.append(' {'+','.join(map(str,q['weights']))+'},')
  with zipfile.ZipFile(base/f'N1-L{i}-source.zip')as z:
   vals=z.read('source/Lib/CommonLib/N1Models.inl').decode()
   code=z.read('source/Lib/CommonLib/N1Score.h').decode()
   assert vals=='constexpr int8_t lut[][64]={\n'+'\n'.join(scores)+'\n};\n'
   assert all(k in code for k in addresses) and code.count('+=lut[')==len(scores)
 # Re-execute discrete integration for every reference pair, with no overwrites of the kit.
 bd.tables=tmp
 bd.results()
 for fn in ['summary','curves','qp','qp_mean','increments','effects','pairs','best']:
  one=rows(tables/(fn+'.csv'));two=rows(tmp/(fn+'.csv'));assert len(one)==len(two)
  for a,b in zip(one,two):
   assert a.keys()==b.keys()
   for col in a:
    if a[col]!=b[col]:eq(a[col],b[col])
print('Verified 384 feature-constrained model files, three source archives, all comparisons, all incremental effects.')
ex=rd(meta/'example.json');program=ix(read('banks'),'mode','axis')['63',str(ex['axis'])]
s=0
for q,r in zip(rd(models/program['model'])['rules'],ex['rows']):
 addr=sum((ex['obs'][idx]<=th)<<i for i,(idx,th)in enumerate(zip(q['fields'],q['thresholds'])))
 assert addr==r['address']and q['weights'][addr]==r['score']
 s+=r['score']
assert s==ex['sum'] and (s+97)//2==ex['grid']
x=(2*ex['r']+1)*ex['p'];y=(1023-2*ex['r'])*ex['q'];assert 512*x//(x+y)==ex['final']
print('Verified one real split-flag lookup and subsequent integer mapping.')
if (tables/'timings.csv').exists():
 samples=cc.defaultdict(list);cores={};times0=read('timings');plan=ix(read('schedule'),'case','ord')
 assert len(times0)==len(plan)==3824
 records=ix(read('points'),'case','mode');seen=set()
 binaries={q['sha256']for q in read('programs')if q['role']=='DecoderApp'}
 for t in times0:
  k,z=t['case'],int(t['mode'])
  assert all(t[field]==v for field,v in plan[k,t['ord']].items())
  assert t['binary']in binaries and int(t['status'])==0
  assert t['verified']==cat[k]['frames']and t['stream']==records[k,str(43 if z==-4 else 63 if z==-3 else max(0,z))]['stream']
  assert cores.setdefault(k,t['core'])==t['core']
  if t['round']=='W':continue
  samples[k,z].append(float(t['cpu']))
  if z>0:seen.add((k,z))
 assert len(seen)==1024
 def median(k,z):return statistics.median(samples[k,z])
 for r in read('clock_points'):
  k=r['case'];z=int(r['mode'])
  assert len(samples[k,z])==(int(r['rounds'])if z else 24)
  eq(r['cpu'],median(k,z));eq(r['ref'],median(k,0));eq(r['ratio'],100*median(k,z)/median(k,0))
 for r in read('timing'):
  ks=[k for k,q in cat.items()if r['cfg']==q['config']]
  z=int(r['mode'])
  eq(r['ratio'],100*sum(median(k,z)for k in ks)/sum(median(k,0)for k in ks))
  eq(r['peak'],max(100*median(k,z)/median(k,0)for k in ks))
 assert len(read('native'))==6 and len(read('full_recon'))==42
 for k in ('LB','RA'):
  assert len({r['recon']for r in read('native')if r['cfg']==k})==1
  v=next(q for q in read('native') if q['cfg']==k and q['mode']=='63')
  u=next(q for q in read('compact')if q['cfg']==k)
  assert u['stream']==v['stream']and u['recon']==v['recon']
  z=next(q for q in read('spv')if q['cfg']==k)
  assert z['recon']==v['recon']and int(z['reject63'])!=0 and int(u['wrong_H_rejected'])!=0
 for k in ('LB_BQMall_s64_f32_q32','RA_Johnny_s64_n33_q32'):
  assert len({r['recon'] for r in read('full_recon')if r['case']==k})==1
 assert all(int(r['status']) for r in read('reject'))
 print('Verified 3824 decoder runs, 1024 candidate streams, 42 whole reconstructions, native and rejection records.')

