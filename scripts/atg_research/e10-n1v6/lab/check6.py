"""Check a N1-V6 archive without media, third-party packages or a compiler."""
import sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'lab'))
from export6 import *
import bd6,metrics6,cpu6,query
if not __debug__:raise RuntimeError('Use normal Python without -O')
def same(x,y):
 if str(x)!=str(y):assert abs(float(x)-float(y))<1.e-8,(x,y)
def equal(a,b):
 assert len(a)==len(b),(len(a),len(b))
 for x,y in zip(a,b):
  assert x.keys()==y.keys()
  for k in x:same(x[k],y[k])
for line in (root/'SHA256SUMS').read_text().splitlines():
 digest,path=line.split('  ',1);assert sha(root/path)==digest,path
assert sha(basezip())=='71115dc4ad5a0dc52d6b23c02a0a0ad5251314ac1c6f7bc323f4f441e720a118'
with zipfile.ZipFile(basezip())as f:
 assert not f.testzip() and len(f.namelist())==373
 hashes={n:hashlib.sha256(f.read(n)).hexdigest() for n in f.namelist()}
 t=f.read('source/Lib/CommonLib/E10Models.inl').decode()
 assert compile_source(31,banks(31)).replace('N1-V6','N1-V5').replace('0xbc1fu','0x9c26u').replace('V6-31-SFRTH_8','V5-38-CoverageY')==t
release=ix(read('release'),'mode');bankinfo=ix(read('models'),'mode')
dic=ix(read('dictionary'),'field')
dev0=ix(read('development'),'mode','bank')
assert len(release)==8 and len(bankinfo)==49 and len(dev0)==98
for i in selected():
 item=bankinfo[str(i),]
 assert int(item['label_bits'])==width(i)and int(item['mask'])==mask(i)
 assert int(item['weight_B'])==1792 and int(item['model_B'])==2180 and int(item['sps'],16)==version(i)
 pieces=banks(i);assert len(pieces)==2
 active=0;allfields=set();distinct=0
 for j,block in enumerate(pieces):
  assert sha(bankname(i,j))==dev0[str(i),str(j)]['model']
  assert len(block['tables'])==(30,26)[j]
  count0=set()
  for r in block['tables']:
   assert len(r['tests'])==6 and len(r['weights'])==64
   assert 0<=min(r['weights'])<=max(r['weights'])<=15
   for col,k in r['tests']:
    x=dic[str(col),];assert enabled(i,x)
    active|=fieldmask(x);count0.add((col,k));allfields.add(col)
  distinct+=len(count0)
 assert active==mask(i)and distinct==int(item['distinct']) and len(allfields)==int(item['fields'])
 dd=diff(i)
 assert item['score']==hashlib.sha256(dd['source/Lib/CommonLib/E10Models.inl']).hexdigest()
 assert (b'n1Bits = '+str(width(i)).encode()+b';')in dd['source/Lib/CommonLib/ContextModelling.cpp']
 assert (b'path.advance('in dd['source/Lib/DecoderLib/BinDecoder.cpp'])==bool(mask(i)&16)
 if str(i)in [k[0]for k in release]:
  assert item['score']==release[str(i),]['score']
  expected=hashes.copy()
  for a in read('changes'):
   if int(a['mode'])==i:expected[a['path']]=a['sha']
  v=hashes.copy();v.update({k:hashlib.sha256(b).hexdigest()for k,b in dd.items()})
  assert expected==v
for t in read('teacher'):
 assert sum(enabled(int(t['mode']),q) for q in fields)==int(t['fields'])
print('Recreated all score code, confirmed 38P, 98 heads, field restrictions and 8 source manifests.')
gr=rd(meta/'grid.json');h=gr['hist']
assert h==[sum(int(r['b'+str(i)])for r in read('areas')if r['role']=='fit')for i in range(16)]
def optimum(lo,hi):
 return min((sum(h[x]*(x-k)**2 for x in range(lo,hi+1)),k)for k in range(lo,hi+1))
def err(a,b):
 v=[optimum(1,a),optimum(a+1,b),optimum(b+1,15)]
 return sum(q[0]for q in v),a,b,*[q[1]for q in v]
assert min(err(a,b)for a,b in itertools.combinations(range(1,15),2))==(gr['err'],8,11,7,10,13)
for t in read('maps'):
 assert int(t['payload'])==int(t['capacity'])==((int(t['grid_width'])*int(t['bits'])+7)//8)*int(t['grid_height'])
assert len(read('areas'))==169 and sum(int(x['n'])for x in read('shards'))==4490461
assert len(read('points'))==800 and len(read('hold_points'))==208
for q in read('refstreams'):
 original=next(t for t in read('points') if t['case']==q['case']and t['mode']=='31')
 assert original['bits']==q['bits']and q['source']==original['reference']
assert len(read('held_decode'))==208 and all(t['status']=='pass'for t in read('held_decode'))
assert len(read('recon'))==52 and len(read('reject'))==11 and all(int(v['status'])for v in read('reject'))
if (tables/'native.csv').exists():
 nat=ix(read('native'),'cfg','mode')
 assert len(nat)==18 and len(read('native_release'))==8
 for t in read('native_release'):
  for c in cfgs:
   v=nat[c,t['mode']]
   assert v['recon']==nat[c,'0']['recon']==t[c.lower()]and t[c+'_stream']==v['stream']
   assert t['decoder']==release[t['mode'],]['DecoderApp']
if (tables/'extra_points.csv').is_file():
 assert len(read('extra_decode'))==80
 for q in read('extra_decode'):
  assert q['status']=='pass'and q['stream']==next(t['stream']for t in read('extra_points')if t['case']==q['case']and t['mode']==q['mode'])
print('Verified optimal 2-bit geometry thresholds, storage accounting, program and reconstruction records.')
with tempfile.TemporaryDirectory()as tmp:
 dest=Path(tmp)
 if (tables/"timing.csv").is_file():shutil.copy2(tables/"timing.csv",dest/"timing.csv")
 for mod in [bd6,metrics6,query]:mod.tables=dest
 for prefix in ['','hold_','extra_']:
  if not (tables/(prefix+'points.csv')).is_file():continue
  bd6.results(prefix)
  for u in ['summary','curves','qp','qp_mean']:equal(read(prefix+u),rows(dest/(prefix+u+'.csv')))
 metrics6.summary();metrics6.summary('hold_','hold_');metrics6.joined()
 query.train_data();query.measure_work();query.cross()
 for t in ['display','contrasts','hold_display','hold_contrasts','branches','effects','margins','pairs','interaction','combined','omit','data','architecture','architecture_qp','stages','work','hold_stages','hold_work']:
  equal(read(t),rows(dest/(t+'.csv')))
print('Direct comparisons, incremental effects, interactions and leave-one-out results verified.')
if (tables/'timings.csv').exists():
 for n,v in cpu6.compute().items():equal(v,read(n))
 import review6
 equal(read('sensitivity'),review6.sensitivity())
 print('All 3216 decoder measurements and time summaries verified.')

