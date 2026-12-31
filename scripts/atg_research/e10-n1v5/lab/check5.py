"""Run from the extracted kit, using a standard Python 3.10+ interpreter."""
import sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'lab'))
from registry import *
import bdv5,held,cpu5,query,kernel
if not __debug__:raise RuntimeError('Run without -O')
def same(x,y):
 if str(x)!=str(y):
  assert abs(float(x)-float(y))<1.e-8,(x,y)
def equal(x,y):
 assert len(x)==len(y)
 for a,b in zip(x,y):
  assert a.keys()==b.keys()
  for col in a:same(a[col],b[col])
for line in (root/'SHA256SUMS').read_text().splitlines():
 sig,k=line.split('  ',1);assert sha(root/k)==sig,k
for f in ('freeze','freeze31'):
 z=rd(meta/(f+'.json'))
 if 'models'in z:
  for u,v in z['learner'].items():assert sha(lab/u)==v
  assert z['train']==sha(tables/'shards.csv')
  z=z['models']
 for u,v in z.items():assert sha(mpath(int(u)))==v
assert entry(21)==entry(30)
r=ix(read('models'),'mode')
for i in range(1,51):
 z=entry(i);item,arms=stats0(i,z,[t['source']for t in read('banks')if int(t['mode'])==i])
 equal([item],[r[str(i),]])
 equal(arms,[t for t in read('banks')if int(t['mode'])==i])
 assert len(z)in(2,4)
 for b in z:
  for t in b['tables']:
   assert len(t['tests'])==6 and len(t['weights'])==64
   assert all(0<=q<1<<int(item['width'])for q in t['weights'])
for i,j in [(8,9),(9,10),(9,11),(9,12),(21,20),(21,22),(21,23),(21,32),(37,38),(45,46),(1,2),(1,3),(1,4)]:
 def addr(n):return [[t['tests']for t in b['tables']]for b in entry(n)]
 assert addr(i)==addr(j)
assert entry(9)[0]==entry(13)[0] and entry(20)[0]==entry(24)[0]
for t in read('release'):
 i=int(t['mode']);k=int(t['layout']);path=root/t['package']
 assert sha(path)==t['src']
 with zipfile.ZipFile(path)as z:
  assert len(z.namelist())==int(t['count'])==373 and not z.testzip()
  assert all(f.startswith('source/')and '..'not in f for f in z.namelist())
  for q in read('changes'):
   if q['package']==path.name:assert hashlib.sha256(z.read(q['path'])).hexdigest()==q['sha']
  src0=kernel.compact(i,k)if k else compile_source(i,entry(i))
  assert z.read('source/Lib/CommonLib/E10Models.inl').decode()==src0
  assert '#define JVET_BJUT_ATG_N1 1' in z.read('source/Lib/CommonLib/TypeDef.h').decode()
  assert t['DecoderApp']==next(s for s in read('binaries')if s['method']==t['dir'])['sha']
x=rd(meta/'example.json')
cols={int(v['field']):int(v['col'])for v in read('fields')};obs=x['observed']
pairs=[tuple(map(int,t))for t in re.findall(r'\{(\d+),(\d+)\}',(lab/'prefix.inc').read_text())]
assert len(pairs)==97
for q in x['computed']:
 z=entry(q['mode'])[int(obs[0]>=10)];s=z['bias']
 for t,record in zip(z['tables'],q['addr']):
  a=sum((obs[cols[i]]<=cut)<<b for b,(i,cut)in enumerate(t['tests']))
  assert [a,t['weights'][a],t['unit']]==record
  s+=t['unit']*t['weights'][a]
 assert s==q['score'];p0,q0=pairs[min(384,max(0,194+s))//4]
 a=(2*obs[1]+1)*p0;b=(1023-2*obs[1])*q0;assert 512*a//(a+b)==q['row']
print('Verified 50 profile identities, four source trees, address controls and an actual event.')
assert len(read('points'))==816 and len(read('hold_points'))==len(read('extra_points'))==96
assert len(read('capture'))==153 and len(read('shards'))==274
assert sum(int(t['n'])for t in read('shards'))==4490461
assert len(read('native'))==20 and len(read('recon'))==52 and len(read('reject'))==7
for c in cfgs:
 obs0=[q for q in read('native')if q['cfg']==c]
 assert len({t['recon']for t in obs0})==1
 for n in (38,45):assert len({q['stream'] for q in obs0 if actual(int(q['mode']))==n})==1
for v in read('recon'):assert v['verified']==cat[v['case']]['frames']
assert all(int(t['status'])!=0 for t in read('reject'))
fit={t['source']for t in read('capture')if t['role']!='test'}
oldfit={t['sha256']for t in read('partition')if t['role']=='fit'}
for key in ('points','hold_points','extra_points'):
 for t in read(key):
  assert t['reference']not in fit and (t['reference']in oldfit)==(key=='extra_points')
with tempfile.TemporaryDirectory()as tmp:
 dest=Path(tmp);bdv5.tables=dest;bdv5.results()
 for k in ['summary','curves','qp','qp_mean']:equal(read(k),rows(dest/(k+'.csv')))
 for v in ('hold','extra'):
  a=read(v+'_points')
  held.sel=list(dict.fromkeys(t['case']for t in a))
  for t in a:
   held.cases[t['case']]=dict(seq=t['seq'],config=t['cfg'],qp=t['qp'])
   same(float(t['rate_kbps']),int(t['bits'])*int(t['fps'])/1000/int(t['frames']))
  for f,out in held.calc(a).items():equal(out,read(f.replace('extra',v)))
 query.tables=dest
 query.summarise();query.resources()
 for k in ['display','contrasts','validation','combined','omit','data','weight_share']:equal(read(k),rows(dest/(k+'.csv')))
print('Verified all direct curves and single-point substitutions, and the three disjoint sets of windows.')
if (tables/'timings.csv').exists():
 for t,v in cpu5.compute().items():equal(v,read(t))
 print('Verified 3728 decodes, medians, worst points, repeated comparisons, and interleaved reference measurements.')

