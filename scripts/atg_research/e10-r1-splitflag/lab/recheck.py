#!/usr/bin/env python3
"""Use Python's standard library to check every stored point/curve, timing and split-table ablation."""
import csv,hashlib,collections,sys,statistics,math
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'ledger'))
import ts_results_ledger as led
def read(k):return list(csv.DictReader((root/'csv'/(k+'.csv')).open(encoding='utf-8-sig')))
def idx(k,*keys):
 rows=read(k);t={tuple(r[x]for x in keys):r for r in rows};assert len(t)==len(rows)
 return t
def check():
 for r in (root/'SHA256SUMS').read_text().splitlines():
  h,p=r.split('  ');assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
 inv=idx('inventory','code');all0=idx('all_modes','short');keys=list(all0)
 assert len(inv)==82 and len(keys)==len(idx('all_modes','sps'))==214
 for t in all0.values():
  m=t['keys'].split();assert len(set(m))==len(m)==int(t['n'])
  assert sum(int(inv[j,]['bits'])*8 for j in m)==int(t['weight_B'])
  assert int(t['n'])<=30 or t['short']in ('B','B-map')
  assert bool(int(t['trail']))==any(int(inv[i,]['trail']) for i in m)
 assert set(all0['T9',]['keys'].split())==set(all0['T9-C',]['keys'].split()+all0['T9-A',]['keys'].split())
 p=idx('rd','short','case');cases=idx('cases','case')
 assert len(p)==214*32+47*16 and len(cases)==48
 pool=collections.defaultdict(list)
 for k,r in cases.items():
  u=p['C',k[0]]
  pool[r['window'],r['cfg'],r['seq']].append(k[0])
  p['Current',k[0]]=dict(u,bits=u['ref_bits'],rate=u['ref_rate'])
 for (n,k),r in p.items():
  w=cases[k,]
  assert abs(int(r['bits'])*int(w['fps'])/1000/int(w['frames'])-float(r['rate']))<1e-7
  assert r['source']==w['source'] and r['ref_bits']==w['ref_bits']
  if n=='Current':continue
  assert r['mode']==all0[n,]['id']and r['header']in ('24','48')
  if n=='Signal':assert int(r['bits'])-int(r['ref_bits'])==int(r['header'])
  assert int(r['peak'])<=int(all0[n,]['n'])
 led.self_test()
 refs=collections.defaultdict(list)
 for r in read('rd_curves'):
  n,ref,win,c,s=(r[a]for a in ['trial','ref','window','cfg','seq'])
  queries=[]
  for k in pool[win,c,s]:
   a0=p[n,k];b=p[ref,k]
   t=dict(qp=int(a0['qp']),test_record_status='pass',anchor_record_status='pass',status='measured')
   for tag,z in [('test',a0),('anchor',b)]:
    t[tag+'_rate_kbps']=float(z['rate'])
    for x in 'yuv':
     assert a0[x]==b[x];t[tag+'_psnr_'+x+'_db']=float(z[x])
   queries.append(t)
  assert sorted(q['qp']for q in queries)==[22,27,32,37]
  a=led.sequence_result(queries);assert a['status']=='complete'and not a['imputed_points']
  for x in led.BD:assert abs(float(r[x])-a[x])<1e-8
  refs[n,ref,win,c].append(a)
 rd=idx('rd_direct','trial','ref','window','cfg')
 assert len(rd)==len(refs)
 for k,s in refs.items():
  assert len(s)==2
  for x in led.BD:assert abs(statistics.mean(w[x]for w in s)-float(rd[k][x]))<1e-8
 for r in read('rd_summary'):
  z=r['short'],r['ref'],r['window'],r['cfg'];assert abs(float(rd[z]['bd_611_pct'])-float(r['increment']))<1e-8
 vals=collections.defaultdict(list)
 for h in read('cpu'):
  assert int(h['status'])==0
  assert p['C'if h['id']=='FD2'else h['id'],h['case']]['digest'if h['id']!='Current'else 'source']==h['stream']
  if int(h['round']):vals[h['part'],h['id'],h['cfg'],h['case']].append(h)
 for h in read('timing'):
  part,c=h['part'],h['cfg'];ks=[k[0]for k,r in cases.items()if r['cfg']==c and r['window']=='main'];assert len(ks)==8
  def total(id0):return sum(statistics.median(float(v['cpu'])for v in vals[part,id0,c,k])for k in ks)
  for k in ks:assert len({t['core']for n in [h['id'],h['ref']]for t in vals[part,n,c,k]})==1
  assert abs(100*total(h['id'])/total(h['ref'])-float(h['pct']))<1e-8
 for f in ['decode','ext_decode']:
  z=read(f)
  for q in z:assert q['status']=='0'and q['stream']==p[q['id'],q['case']]['digest']
  assert sum(1 for q in z if int(q['frames'])==3)==(298 if f=='decode'else 428)
 for f,k in [('in','T9'),('out','C')]:
  for win in ('main','hold'):
   for cfg in ('LB','RA'):
    v=[a for a in read('diag_attribution')if (a['series'],a['window'],a['cfg'])==(f,win,cfg)]
    assert len(v)==4
    bd=lambda n:float(rd[n,'Current',win,cfg]['bd_611_pct'])
    assert abs(sum(float(t['shapley_pp'])for t in v)-bd(k)+bd('T9-C'))<1e-8
 fpt=idx('factor_points','short','case');fsummary=collections.defaultdict(list)
 for q in read('factor_curves'):
  h,g,w,c,seq=(q[f]for f in ['trial','ref','window','cfg','seq'])
  test=[]
  for k in pool[w,c,seq]:
   z=dict(qp=int(cases[k,]['qp']),test_record_status='pass',anchor_record_status='pass',status='measured')
   for tag,n in [('test',h),('anchor',g)]:
    r=fpt[n,k]if (n,k)in fpt else p[n,k]
    z[tag+'_rate_kbps']=float(r['rate'])
    for x in 'yuv':z[tag+'_psnr_'+x+'_db']=float(r[x])
   test.append(z)
  ans=led.sequence_result(test);assert ans['status']=='complete'
  for x in led.BD:assert abs(ans[x]-float(q[x]))<1e-8
  fsummary[h,g,w,c].append(ans)
 for k,r in idx('factor_direct','trial','ref','window','cfg').items():
  assert len(fsummary[k])==2
  for x in led.BD:assert abs(statistics.mean(u[x]for u in fsummary[k])-float(r[x]))<1e-8
 if (root/'csv/precision.csv').is_file():
  tt=collections.defaultdict(list)
  for r in read('balance')+read('cpu_ext'):
   if r['id']in ('U6','C','FD2')and int(r['round'])>0:
    assert r['status']=='0'and r['stream']==p['C' if r['id']=='FD2'else r['id'],r['case']]['digest']
    for w in ('combined',r['part']):tt[w,r['id'],r['case']].append(float(r['cpu']))
  for q in read('precision'):
   r=q['stage'];ref=q['ref'];seq=[k[0]for k,v in cases.items()if v['window']=='main'and v['cfg']==q['cfg']]
   for k in seq:assert len(tt[r,'U6',k])==len(tt[r,ref,k])==int(q['rounds'])
   total=lambda h:sum(statistics.median(tt[r,h,k])for k in seq)
   assert abs(100*total('U6')/total(ref)-float(q['pct']))<1e-8
 print('OK',len(keys),'modes,',len(p)-48,'points,',len(rd),'direct comparisons,',len(read('cpu')),'decoder runs')
if __name__=='__main__':check()
