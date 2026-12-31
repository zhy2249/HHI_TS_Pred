"""Rerun from the unzipped kit, with no codec binaries or videos."""
from pathlib import Path
import csv,sys,hashlib,zipfile,statistics,json
from collections import defaultdict
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base/'ledger'))
import ts_results_ledger as bd
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(name):
 with (base/'tables'/(name+'.csv')).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def eq(a,b):assert abs(float(a)-float(b))<1e-8,(a,b)
bd.self_test()
record=next(r for r in read('programs')if r['role']=='source')
source=base/record['name'];assert sha(source)==record['sha256']
with zipfile.ZipFile(source)as z:
 assert z.testzip()==None and all(s.startswith('source/')for s in z.namelist())
 assert hashlib.sha256(z.read('source/Lib/CommonLib/NXForest.inl')).hexdigest()==json.loads((base/'metadata/freeze.json').read_text())['bank']
 for s in read('sources'):
  if s['path'].startswith('source/'):assert s['release']==hashlib.sha256(z.read(s['path'])).hexdigest()
  else:assert s['release']==sha(base/s['path'])
freeze=json.loads((base/'metadata/freeze.json').read_text())
for f,sig in freeze['models'].items():assert sig==sha(base/'models'/f),f
assert len(freeze['models'])==376 and sha(base/'lab/fit.cpp')==freeze['train']
cases=read('points')
ref={(q['group'],q['mask'],q['cfg'],q['seq'],q['qp']):q for q in cases}
assert len(ref)==len(cases)==2160
qr=read('qp')
qpindex={(q['group'],q['mask'],q['base'],q['cfg'],q['title'],q['qp']):q for q in qr}
assert len(qpindex)==len(qr)==6592
expected=read('summary');assert len(expected)==824
for row in expected:
 g,m,h,c=(row[n]for n in ['group','mask','base','cfg'])
 sub=[]
 for s in ['BQMall','Johnny']:
  curve=[]
  for qp in ['22','27','32','37']:
   point=dict(qp=int(qp),status='measured',test_record_status='pass',anchor_record_status='pass')
   for tag,i in [('anchor',h),('test',m)]:
    q=ref[g,i,c,s,qp]
    point[tag+'_rate_kbps']=float(q['rate_kbps'])
    for z in 'yuv':point[tag+'_psnr_'+z+'_db']=float(q[z])
   curve.append(point)
  result=bd.sequence_result(curve);assert result['status']=='complete' and not result['imputed_points']
  sub.append(result)
  for p in curve:
   r=bd.qp_result(curve,p['qp']);assert not r['calculation_error']
   t=qpindex[g,m,h,c,s,str(p['qp'])]
   for field in bd.BD:eq(r[field],t[field])
 for field in bd.BD:eq(statistics.mean(u[field]for u in sub),row[field])
print('OK, 824 comparisons, 6592 single QP substitutions, all channel components.')
timing=read('timings');assert len(timing)==8096
samples=defaultdict(list);bygroup={}
for t in timing:
 g,k,i=t['group'],t['case'],t['mask']
 p=ref[g,str(max(int(i),0)),t['cfg'],t['seq'],t['qp']]
 assert t['stream']==p['stream']and p['frames']==t['verified']and t['status']=='0'
 if (g,k) in bygroup:assert bygroup[g,k]==t['core']
 bygroup[g,k]=t['core']
 if t['round']!='W':samples[g,k,i].append(float(t['cpu']))
tpoints=read('clock_points')
for t in tpoints:
 g,k,i=t['group'],t['case'],t['mask']
 assert len(samples[g,k,i])==(int(t['rounds'])if int(i)else 12)
 refTime=statistics.median(samples[g,k,'0']);now=statistics.median(samples[g,k,i])
 eq(t['cpu'],now);eq(t['ref'],refTime);eq(t['ratio'],100*now/refTime)
for t in read('clock_summary'):
 cluster=[z for z in tpoints if all(t[i]==z[i]for i in ('group','cfg','mask'))]
 assert len(cluster)==8
 eq(t['ratio'],100*sum(float(j['cpu'])for j in cluster)/sum(float(j['ref'])for j in cluster))
 eq(t['worst_pct'],max(float(j['ratio'])for j in cluster))
assert len(read('overview'))==130 and len(read('native'))==12
print('OK, 8096 timing checks, source identity, models and 130 test profiles confirmed.')
