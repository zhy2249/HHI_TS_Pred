from pathlib import Path
import csv,sys,zipfile,hashlib,statistics
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base/'ledger'))
import ts_results_ledger as l
def read(f):return list(csv.DictReader((base/'tables'/(f+'.csv')).open(encoding='utf-8-sig')))
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
l.self_test()
for r in read('programs'):
 if r['identity']=='source':
  f=base/r['artifact'];assert digest(f)==r['sha256']
  with zipfile.ZipFile(f)as z:
   assert not z.testzip()and all(str(k).startswith('source/')for k in z.namelist())
   cache=hashlib.sha256(z.read('source/Lib/CommonLib/N1Tables.inl')).hexdigest()
   assert cache==next(row['sha256'] for row in read('programs') if row['version']=='N1-R2' and row['identity']=='tables')
q=read('bvi_points');s=read('summary');clock=read('timings');total=0
assert len(clock)==2400 and all(v['status']=='0' for v in clock)
for cfg in ('LB','RA'):
 for i in range(1,33):
  results=[];t0=0;t1=0
  for name in ('BQMall','Johnny'):
   curve=[]
   for r in sorted((a for a in q if a['seq']==name and a['cfg']==cfg and int(a['mask'])==i),key=lambda a:int(a['qp'])):
    rec=dict(qp=int(r['qp']),status='measured',test_record_status='pass',anchor_record_status='pass',test_rate_kbps=float(r['rate_kbps']),anchor_rate_kbps=float(r['anchor_kbps']))
    for c in 'yuv':rec['anchor_psnr_'+c+'_db']=rec['test_psnr_'+c+'_db']=float(r[c])
    curve.append(rec)
    cpu=lambda n:[float(t['cpu'])for t in clock if t['case']==r['case'] and t['round']!='W' and int(t['mask'])==n]
    assert len(cpu(i))==4 and len(cpu(0))==12
    t0+=statistics.median(cpu(0));t1+=statistics.median(cpu(i))
   y=l.sequence_result(curve);assert y['status']=='complete';results.append(y)
  expected=next(a for a in s if a['cfg']==cfg and a['kind']=='single_or_joint' and a['candidate']=='bvi'+str(i))
  for k in l.BD:assert abs(statistics.mean(z[k]for z in results)-float(expected[k]))<1e-8
  measured=next(a for a in read('clock_summary')if a['cfg']==cfg and int(a['mask'])==i)
  assert abs(100*t1/t0-float(measured['ratio']))<1e-8
  total+=1
print('OK: 64 four-point aggregate BD-rate results, timing ratios and source identity verified.',total)
