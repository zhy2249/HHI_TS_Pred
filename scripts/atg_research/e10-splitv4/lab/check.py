"""Run from an unpacked directory. Standard-library Python 3.10+, no video inputs."""
import csv,sys,json,hashlib,zipfile,tempfile,statistics,collections,os
from pathlib import Path
unpacked=Path(__file__).resolve().parent
sys.path.insert(0,str(unpacked/'lab'))
from scope import *
import export,compact,bd
if not __debug__:raise SystemExit('Use Python without -O')
def eq(x,y):assert abs(float(x)-float(y))<1.e-8,(x,y)
for line in (unpacked/'SHA256SUMS').read_text().splitlines():
 sig,key=line.split('  ',1);assert sig==sha(unpacked/key),key
for row in read('programs'):
 if row['role']=='source':
  file=unpacked/row['name'];assert sha(file)==row['sha256']
  with zipfile.ZipFile(file)as q:
   assert not q.testzip()and all(f.startswith('source/')for f in q.namelist())
   for f in read('changes'):
    if f['release']==row['version']:assert hashlib.sha256(q.read(f['path'])).hexdigest()==f['digest']
zz=rd(meta/'frozen.json')
for k,s in zz['model'].items():assert sha(models/k)==s
assert len(zz['model'])==52 and sha(tables/'samples.csv')==zz['samples']
for k,v in zz['learner'].items():assert sha(lab/k)==v
with tempfile.TemporaryDirectory()as temp:
 tmp=Path(temp)
 export.cm=tmp;export.tables=tmp;export.meta=tmp
 shutil.copy2(tables/'samples.csv',tmp/'samples.csv')
 export.export()
 for n0 in ['banks','models','selection']:
  assert sha(tables/(n0+'.csv'))==sha(tmp/(n0+'.csv'))
 assert sha(tmp/'N1Models.inl')==zz['bank']
 with zipfile.ZipFile(unpacked/'N1-V4-source.zip')as zip0:assert zip0.read('source/Lib/CommonLib/N1Models.inl')==(tmp/'N1Models.inl').read_bytes()
 # Check the exact weights and address expressions of the two compact releases.
 for g in (4,8):
  with zipfile.ZipFile(unpacked/f'N1-V4-Q{g}-source.zip')as z:
   assert z.read('source/Lib/CommonLib/N1Models.inl').decode()==compact.materialize(g)
 # Re-execute discrete integration for every reference pair, with no overwrites of the kit.
 bd.tables=tmp
 bd.results()
 for fn in ['summary','curves','qp','qp_mean','increments','effects','pairs','best']:
  one=rows(tables/(fn+'.csv'));two=rows(tmp/(fn+'.csv'));assert len(one)==len(two)
  for a,b in zip(one,two):
   assert a.keys()==b.keys()
   for col in a:
    if a[col]!=b[col]:eq(a[col],b[col])
print('Verified 52 model files, three source archives, all 2,610 comparisons, all incremental effects.')
assert len(read('summary'))==2610 and len(read('increments'))==192
assert all(t['non_F']=='identical'for t in read('fix'))
assert all(r['models']==zz['bank'] for r in read('audit'))
assert len(read('points'))==1616
import conditions
for k,records in zip(['sf_distinct','field_usage'],conditions.gather()):
 assert read(k)==[{f:str(v) for f,v in r.items()} for r in records]
import example
e=rd(meta/'example.json')
with zipfile.ZipFile(unpacked/'N1-V4-source.zip')as z:
 odds=[tuple(map(int,t)) for t in re.findall(r'\{(\d+),(\d+)\}',z.read('source/Lib/CommonLib/N1Odds.h').decode())]
 assert len(odds)==97 and example.score(e['obs'],e['raw'],odds)==e['runs']
 assert e['obs'][0]==3 and e['raw']==222 and e['y']==1
 print('Reproduced a real BQMall split event for 10 models, including signed packed scores.')
if (tables/'timings.csv').exists():
 samples=cc.defaultdict(list);cores={};times0=read('timings');plan=ix(read('schedule'),'case','ord')
 assert len(times0)==len(plan)==4848
 records=ix(read('points'),'case','mode');seen=set()
 binaries={q['sha256']for q in read('programs')if q['role']=='DecoderApp'}
 for t in times0:
  k,z=t['case'],int(t['mode'])
  assert all(t[field]==v for field,v in plan[k,t['ord']].items())
  assert t['binary']in binaries and int(t['status'])==0
  assert t['verified']==cat[k]['frames']and t['stream']==records[k,str(227 if z==-4 else 127 if z==-3 else max(0,z))]['stream']
  assert cores.setdefault(k,t['core'])==t['core']
  if t['round']=='W':continue
  samples[k,z].append(float(t['cpu']))
  if z>0:seen.add((k,z))
 assert len(seen)==1600
 def median(k,z):return statistics.median(samples[k,z])
 for r in read('clock_points'):
  k=r['case'];z=int(r['mode'])
  assert len(samples[k,z])==(int(r['rounds'])if z else 28)
  eq(r['cpu'],median(k,z));eq(r['ref'],median(k,0));eq(r['ratio'],100*median(k,z)/median(k,0))
 for r in read('timing'):
  ks=[k for k,q in cat.items()if r['cfg']==q['config']]
  z=int(r['mode'])
  eq(r['ratio'],100*sum(median(k,z)for k in ks)/sum(median(k,0)for k in ks))
  eq(r['peak'],max(100*median(k,z)/median(k,0)for k in ks))
 assert len(read('native'))==10 and len(read('recon'))==56
 for k in ('LB','RA'):
  assert len({r['recon']for r in read('native')if r['cfg']==k})==1
  for i in ('127','227'):
   v=next(q for q in read('native') if q['cfg']==k and q['mode']==i)
   u=next(q for q in read('compact')if q['cfg']==k and q['mode']==i)
   assert u['stream']==v['stream']and u['recon']==v['recon']
 for k in ('LB_BQMall_s64_f32_q32','RA_Johnny_s64_n33_q32'):
  assert len({r['recon'] for r in read('recon')if r['case']==k})==1
 assert all(int(r['status']) for r in read('reject'))
 import pair_clock
 aa=pair_clock.paired()
 assert len(aa)==len(read('paired_cpu'))==100
 for a,b in zip(aa,read('paired_cpu')):
  for col in a:
   if str(a[col])!=b[col]:eq(a[col],b[col])
 print('Verified 4848 decoder runs, 1600 candidate streams, 56 whole reconstructions, native and rejection records.')

