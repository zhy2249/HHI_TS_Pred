#!/usr/bin/env python3
"""Run python3 -B recheck.py in the extracted FD2 data package. No codec binaries needed."""
from pathlib import Path
import sys,csv,hashlib,collections,statistics,itertools
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base/'ledger'))
import ts_results_ledger as led
def records(n):return list(csv.DictReader((base/'csv'/(n+'.csv')).open(encoding='utf-8-sig')))
def table(n,*keys):
  q=records(n);a={tuple(t[k] for k in keys):t for t in q}
  assert len(q)==len(a);return a
def check():
 led.self_test()
 for s in (base/'SHA256SUMS').read_text().splitlines():
  h,f=s.split('  ');assert hashlib.sha256((base/f).read_bytes()).hexdigest()==h,f
 m=records('versions');assert len(m)==len(set(z['sps']for z in m))==len(set(z['route'] for z in m))==210
 assert {int(z['mode']) for z in m}==set(range(1,211))
 assert len(table('register','id'))==859
 assert len(records('parts'))==60
 for family,n in enumerate([4,3,3,3,4,3],1):
  for origin in '123':
   masks=[int(r['mask'])for r in m if r['task']==str(family) and r['source']==origin and int(r['mask'])]
   assert sorted(masks)==list(range(1,2**n))
 assert len(table('all_modes','sps'))==len(table('all_catalog','mode'))==211
 for label in ['','hold_']:
  phase='hold'if label else 'main'
  a=table('hold_detail'if label else'points','id','case')
  assert len(a)==3360
  if not label:
   legacy=table('original','method','case')
   assert len(legacy)==384
   for r in a.values():
    if int(r['mode'])<=24:
     v=legacy[r['method'],r['case']]
     for k in ['bits','ref_bits','source','digest']:assert v[k]==r[k]
  xtra=[d for d in records('x7_points') if d['window']==phase]
  assert len(xtra)==16
  for q in xtra:
   assert q['parent']==a['C-六项',q['case']]['digest']
   a['X7',q['case']]=q
  seq=collections.defaultdict(set)
  for r in list(a.values()):
   a['Current',r['case']]=dict(r,rate=r['ref_rate'],bits=r['ref_bits'])
   seq[r['cfg'],r['seq']].add(r['case'])
  assert len(seq)==4
  out=collections.defaultdict(list)
  for r in records(label+'curves')+[d for d in records('x7_curves')if d['window']==phase]:
   u,v,c,s=(r[k]for k in ['trial','ref','cfg','seq']);data=[]
   for k in sorted(seq[c,s]):
    one,two=a[u,k],a[v,k];assert one['source']==two['source']
    z=dict(qp=int(one['qp']),test_record_status='pass',anchor_record_status='pass',status='measured')
    for role,entry in [('test',one),('anchor',two)]:
     z[role+'_rate_kbps']=float(entry['rate'])
     for ch in 'yuv':
      assert one[ch]==two[ch];z[role+'_psnr_'+ch+'_db']=float(entry[ch])
    data.append(z)
   assert sorted(t['qp']for t in data)==[22,27,32,37]
   q=led.sequence_result(data);assert q['status']=='complete'and not q['imputed_points']
   for f in led.BD:assert abs(q[f]-float(r[f]))<1e-7,(r,f)
   out[u,v,c].append(q)
  trials=records(label+'direct')+[d for d in records('x7_direct')if d['window']==phase];assert len(trials)==len(out)
  for r in trials:
   w=out[r['trial'],r['ref'],r['cfg']];assert len(w)==2
   for f in led.BD:assert abs(statistics.mean(q[f]for q in w)-float(r[f]))<1e-7
  print(label or 'main',len(a)-16,len(out),'verified')
 for phase in (0,1):
  blocks=collections.defaultdict(list)
  for p in records('cpu'+str(phase)):
   assert p['status']=='0' and int(p['n'])=={'LB':32,'RA':33}[p['cfg']]
   if int(p['round'])<=int(not phase):continue
   assert not p['recon'];blocks[p['id'],p['cfg'],p['case']].append(p)
  for r in records('time1' if phase else 'time_clean'):
   c=r['cfg'];u=r['id']
   keys=[k for a1,c1,k in blocks if c==c1 and a1==u];assert len(keys)==8
   def total(v):
    return sum(statistics.median(float(e['cpu'])for e in blocks[v,c,k])for k in keys)
   assert abs(float(r['ratio'])-100*total(u)/total('Current'))<1e-7
 if (base/'csv/x7_time.csv').exists():
  cpu=records('x7_cpu');assert len(cpu)==192
  for r in records('x7_time'):
   def elapsed(n):
    by=collections.defaultdict(list)
    for p in cpu:
     assert p['status']=='0'
     if p['cfg']==r['cfg']and p['id']==n and int(p['round']):by[p['case']].append(float(p['cpu']))
    assert len(by)==8
    return sum(statistics.median(t)for t in by.values())
   assert abs(100*elapsed(r['id'])/elapsed('Current')-float(r['ratio']))<1e-7
 print('FD2 decode timing and BD checks passed.')
if __name__=='__main__':check()
