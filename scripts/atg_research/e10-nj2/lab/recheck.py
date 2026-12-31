#!/usr/bin/env python3
from pathlib import Path
from collections import defaultdict
import csv,sys,hashlib,statistics,math
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'ledger'))
import ts_results_ledger as led
def read(k):return list(csv.DictReader((root/'csv'/(k+'.csv')).open(encoding='utf-8-sig')))
def idx(k,*names):
 a=read(k);r={tuple(t[v]for v in names):t for t in a}
 assert len(r)==len(a);return r
def verify():
 for t in (root/'SHA256SUMS').read_text().splitlines():
  h,name=t.split('  ');assert hashlib.sha256((root/name).read_bytes()).hexdigest()==h,name
 led.self_test()
 names=idx('modes','name')
 assert len(names)==len(idx('modes','sps'))==350
 for (_,),r in names.items():
  assert len(r['keys'].split())==int(r['tables'])
  assert len(set(r['keys'].split()))==int(r['tables'])
  assert int(r['tables'])<=56 or r['family']=='H'
  assert sum(map(int,r['sizes'].split()))==int(r['sum_local'])
 assert len(read('bvi'))==137 and sum(int(t['events'])for t in read('bvi'))==8967392
 old=idx('identity','case','name')
 cases=idx('cases','case');cases.update(idx('later_cases','case'))
 assert len(cases)==64 and not {q['source']for q in cases.values()}&{z['source']for z in read('bvi')}
 d=idx('points','name','case')
 assert len(d)==16800
 d.update(idx('later_points','name','case'));slices=defaultdict(list);topics=defaultdict(list)
 for (k,),r in cases.items():
  d['Current',k]=dict(d['R-ALL',k],digest=r['source'],rate=r['ref_rate'],bits=r['ref_bits'])
  slices[r['window'],r['cfg'],r['seq']].append(k);topics[k.rsplit('_q',1)[0]].append(k)
 for (u,k),q in d.items():
  r=cases[k,];assert q['source']==r['source']
  assert abs(float(q['rate'])-int(q['bits'])*int(q['fps'])/int(q['frames'])/1000)<1.e-7
  if u=='Current':continue
  assert q['header']in ('24','48')and int(q['peak'])<=max(map(int,names[u,]['sizes'].split()))
  if (k,u)in old:assert old[k,u]['stream']==q['digest'] and q['bits']==old[k,u]['bits']
 assert len(old)==2160
 for r in read('factor_points'):
  k=r['case'];u=r['name'];b,p=u.split('-');h=b.split('_')[0]+'-'+p
  assert all(r[t]==d[h,k][t]for t in ['source','s','q','h','b','peak'])
  d[u,k]=r
 def calc(r,ks):
  zz=[]
  for k in ks:
   d0=dict(qp=int(cases[k,]['qp']),test_record_status='pass',anchor_record_status='pass',status='measured')
   for role,x in [('test',r['trial']),('anchor',r['ref'])]:
    t=d[x,k];d0[role+'_rate_kbps']=float(t['rate'])
    for n in 'yuv':
     assert t[n]==cases[k,][n];d0[role+'_psnr_'+n+'_db']=float(t[n])
   zz.append(d0)
  assert sorted(x['qp']for x in zz)==[22,27,32,37]
  s=led.sequence_result(zz);assert s['status']=='complete'and not s['imputed_points']
  for key in led.BD:assert abs(s[key]-float(r[key]))<1.e-8
  return s
 for kind in ['','later_','factor_']:
  extra=kind=='later_';fields=['trial','ref','group']if extra else ['trial','ref','window','cfg']
  out=idx(kind+('summary'if extra else'direct'),*fields);rows=defaultdict(list)
  for r in read(kind+'curves'):
   ks=topics[r['segment']]if extra else slices[r['window'],r['cfg'],r['seq']]
   y=calc(r,ks);rows[tuple(r[x]for x in fields)].append(y)
  assert len(out)==len(rows)
  for key,values in rows.items():
   assert len(values)==(int(out[key]['count'])if extra else 2)
   for m in led.BD:assert abs(float(out[key][m])-statistics.mean(s[m]for s in values))<1.e-8
  print(kind or 'main',len(rows),'comparisons verified')
 raw=read('cpu');items=defaultdict(list)
 for q in raw+read('decode'):
  u='R-ALL'if q['name']in ('ER1','FD2')else q['name']
  assert q['status']=='0' and q['stream']==d[u,q['case']]['digest']
  if 'round'in q and q['round']!='0':items[q['block'],q['name'],q['case']].append(q)
 assert len([q for q in read('decode')if q['frames']=='3'])==700
 for q in read('later_decodes'):assert q['status']=='0'and q['stream']==d[q['name'],q['case']]['digest']
 for q in read('timing'):
  s,u,b=q['block'],q['trial'],q['ref'];ks=[k[0]for k,c in cases.items()if c['window']=='main' and c['cfg']==q['cfg']]
  assert len(ks)==8
  for k in ks:assert len({r['core']for label in [u,b]for r in items[s,label,k]})==1
  sec=lambda h:sum(statistics.median(float(r['cpu']) for r in items[s,h,k])for k in ks)
  assert abs(100*sec(u)/sec(b)-float(q['pct']))<1e-8
 for row in read('repeat'):assert row['original']==row['repeat']
 for x in read('final_training'):
  f=root/'models'/x['name']
  assert hashlib.sha256(f.read_bytes()).hexdigest()==x['sha']
  z=f.read_text().splitlines()
  assert int(z[0])==len(z)-1
  for v in z[1:]:
   s=[int(x)for x in v.split()]
   assert len(s)==70 and set(s[1:4])<={-2,-1,0,1,2}and 0<=min(s[6:])<=max(s[6:])<=15
 print('OK 350 modes, 2160 historical files,',len(raw),'timing runs and model hashes')
if __name__=='__main__':verify()
