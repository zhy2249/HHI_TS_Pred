#!/usr/bin/env python3
"""Verify the NJ1 short-window report using the packaged project ledger, with no codec execution."""
from pathlib import Path
from collections import defaultdict
import csv,hashlib,sys,statistics,itertools,math
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'ledger'))
import ts_results_ledger as led
def read(n):return list(csv.DictReader((root/'csv'/(n+'.csv')).open(encoding='utf-8-sig')))
def group(k,*keys):
 arr=read(k);z={tuple(v[key] for key in keys):v for v in arr}
 assert len(arr)==len(z);return z
def run():
 for line in (root/'SHA256SUMS').read_text().splitlines():
  h,f=line.split('  ');assert hashlib.sha256((root/f).read_bytes()).hexdigest()==h,f
 led.self_test()
 modes=group('modes','name');d=group('points','name','case');cases=group('cases','case')
 assert len(modes)==len(group('modes','sps'))==290 and len(d)==12768 and len(cases)==48
 refs=group('proof','name','case');assert len(refs)==1328
 id0=group('banks','index')
 cells=group('inventory','name')
 assert len(id0)==56 and len(cells)==144
 for (name,),q in modes.items():
  banks=[id0[i,]for i in q['units'].split()];y=[set(t['keys'].split())for t in banks]
  assert [int(b['task'])for b in banks]==[0,1,2,3]
  assert sum(map(len,y))==int(q['sum_local'])
  vals=set.union(*y)
  assert len(vals)==int(q['tables']) and vals==set(q['keys'].split())
  assert sum(int(cells[j,]['bits'])*8 for j in vals)==int(q['weight_B'])
  assert bool(int(q['trail']))==any(int(cells[j,]['trail'])for j in vals)
 for item in read('links'):
  q=modes[item['name'],];assert q['id']==item['mode'] and q['sps']==item['sps']
 points=defaultdict(list)
 for k,v in cases.items():
  x=d['R-ALL',k[0]]
  points[v['window'],v['cfg'],v['seq']].append(k[0])
  d['Current',k[0]]=dict(x,bits=v['ref_bits'],rate=v['ref_rate'],digest=v['source'])
 for (u,k),t in d.items():
  v=cases[k,];assert abs(float(t['rate'])-int(t['bits'])*int(v['fps'])/1000/int(v['frames']))<1e-6
  assert t['source']==v['source'] and all(t[q]==v[q]for q in ['qp','y','u','v','frames','ref_bits'])
  if u=='Current':continue
  assert int(t['header'])in (24,48) and t['id']==modes[u,]['id']
  assert int(t['peak'])<=max(map(int,modes[u,]['sizes'].split()))
  if (u,k)in refs:assert refs[u,k]['digest']==t['digest']and refs[u,k]['ref_bits']==t['bits']
 direct=group('direct','trial','ref','window','cfg');comp=defaultdict(list)
 for r in read('curves'):
  trial,ref,w,c,seq=[r[t]for t in ('trial','ref','window','cfg','seq')]
  m=[]
  for k in points[w,c,seq]:
   a=dict(qp=int(cases[k,]['qp']),test_record_status='pass',anchor_record_status='pass',status='measured')
   for title,item in [('test',trial),('anchor',ref)]:
    z=d[item,k]
    a[title+'_rate_kbps']=float(z['rate'])
    for f in 'yuv':a[title+'_psnr_'+f+'_db']=float(z[f])
   m.append(a)
  assert sorted(z['qp']for z in m)==[22,27,32,37]
  z=led.sequence_result(m);assert z['status']=='complete'and not z['imputed_points']
  for key in led.BD:assert abs(z[key]-float(r[key]))<1e-8
  comp[trial,ref,w,c].append(z)
 assert len(comp)==len(direct)==4872
 for k,v in direct.items():
  assert len(comp[k])==2
  for field in led.BD:assert abs(float(v[field])-statistics.mean(z[field]for z in comp[k]))<1e-8
 for r in read('summary'):
  h,b,w,c=(r[k]for k in ['name','ref','window','cfg'])
  assert abs(float(r['bd'])-float(direct[h,'Current',w,c]['bd_611_pct']))<1e-9
  if r['increment']:assert abs(float(r['increment'])-float(direct[h,b,w,c]['bd_611_pct']))<1e-9
 chk=defaultdict(list)
 for t in read('attribution'):
  if t['shapley_pp']:chk[t['joint'],'Current',t['window'],t['cfg']].append(float(t['shapley_pp']))
 for k,r in chk.items():assert len(r)==4 and abs(sum(r)-float(direct[k]['bd_611_pct']))<1e-8
 obs=defaultdict(list)
 for q in read('cpu')+read('decode'):
  assert q['status']=='0'
  u=q['name'];h='R-ALL'if u in ('ER1','FD2')else u
  assert d[h,q['case']]['digest']==q['stream']
  if 'round'in q and q['round']!='0':obs[q['block'],u,q['case']].append(q)
 for v in read('timing'):
  x,u,ref,c=(v[k]for k in ['block','trial','ref','cfg'])
  ks=[k[0]for k,z in cases.items()if z['window']=='main'and z['cfg']==c]
  assert len(ks)==8
  def duration(z):return sum(statistics.median(float(row['cpu'])for row in obs[x,z,k])for k in ks)
  for k in ks:assert len({q['core']for z in (u,ref)for q in obs[x,z,k]})==1
  assert abs(100*duration(u)/duration(ref)-float(v['pct']))<1e-8
 assert len([t for t in read('decode')if t['frames']=='3'])==580
 assert len(read('native'))==6
 print('verified',len(modes),'profiles,',len(d)-len(cases),'points,',len(comp),'comparisons,',len(read('cpu')),'decode runs')
if __name__=='__main__':run()
