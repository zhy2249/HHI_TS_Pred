#!/usr/bin/env python3
"""Recheck NJ3-Q1 rates, timings and metadata. This is a file audit only."""
from pathlib import Path
import csv,hashlib,statistics as stats,itertools,sys,collections,functools,json
home=Path(__file__).resolve().parent
sys.path.insert(0,str(home/'ledger'))
import ts_results_ledger as led
def read(n):
 with (home/'csv'/(n+'.csv')).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def index(n,*cols):
 a=read(n);z={tuple(q[k] for k in cols):q for q in a}
 assert len(a)==len(z)
 return z
def same(x,y):assert abs(float(x)-float(y))<1e-9,(x,y)
def audit():
 if not __debug__:raise ValueError('Disable -O')
 for s in (home/'SHA256SUMS').read_text().splitlines():
  h,k=s.split('  ',1);assert hashlib.sha256((home/k).read_bytes()).hexdigest()==h
 led.self_test()
 signals=index('modes','name')
 assert len(signals)==53 and len(index('modes','id'))==53 and len(index('modes','sps'))==53
 assert signals['Full',]['sps']=='0xAC82'and signals['Full',]['id']=='386'
 terms=read('spec')
 assert len(terms)==11 and sum(int(t['n'])for t in terms)==150 and sum(int(t['bytes'])for t in terms)==5952
 for r in signals.values():
  terms0=[p for p in terms if int(r['mask'])>>int(p['f'])&1]
  assert [p['tag']for p in terms0]==r['q'].split()
  assert sum(int(p['n'])for p in terms0)+204*int(r['base'])==int(r['n'])
  assert sum(int(p['bytes'])for p in terms0)+7360*int(r['base'])==int(r['weight_B'])
 assert len(read('files'))==324 and len(read('changes'))==6
 assert all(t['before']!=t['after']for t in read('changes'))
 weights=next(q for q in read('files')if q['file'].endswith('E10Models.inl'))
 assert weights['now']==weights['parent']=='1664710edba8e8e12f2fd3205b7d4e785cb5a4398dd5f7096b6bb22ce64347e6'
 cases=index('cases','case');pts=index('points','name','case')
 assert len(cases)==64 and len(pts)==53*64 and len(read('proof'))==64
 paths=collections.defaultdict(list);scopes=collections.defaultdict(list)
 for (k,),q in cases.items():
  s=k.rsplit('_q',1)[0];paths[s].append(k)
  for w in [q['window'],*q['pools'].split()]:
   if s not in scopes[w,q['cfg']]:scopes[w,q['cfg']].append(s)
  assert pts['Current',k]['digest']==q['source']
  assert int(pts['Empty',k]['bits'])==int(q['ref_bits'])+int(pts['Empty',k]['header'])
 for r in read('proof'):
  assert r['reference']==r['empty_payload']==r['full']=='exact'and r['inverse']=='ok'
  assert r['original']==pts['Full',r['case']]['digest']and r['n']=='53'
 for (n,k),q in pts.items():
  assert all(q[c]==cases[k,][c]for c in ['source','seq','qp','window','frames','fps','ref_bits','ref_rate','y','u','v'])
  assert q['id']==signals[n,]['id']and int(q['header'])in ([0]if n=='Current'else [24,48])
  same(q['rate'],int(q['bits'])*int(q['fps'])/int(q['frames'])/1000)
 @functools.lru_cache(None)
 def curve(a,b,s,only):
  rows=[];wins=ties=0
  for k in paths[s]:
   q=int(cases[k,]['qp']);t=dict(qp=q,status='measured',test_record_status='pass',anchor_record_status='pass')
   u=a if only in (0,q)else b
   for role,z in [('test',u),('anchor',b)]:
    x=pts[z,k];t[role+'_rate_kbps']=float(x['rate'])
    for i in 'yuv':t[role+'_psnr_'+i+'_db']=float(x[i])
   rows.append(t)
   aa=int(pts[u,k]['bits']);bb=int(pts[b,k]['bits']);wins+=aa<bb;ties+=aa==bb
  assert sorted(v['qp']for v in rows)==[22,27,32,37]
  r=led.sequence_result(rows);assert r['status']=='complete'and not r['imputed_points']
  return dict(**{i:r[i] for i in led.BD},wins=wins,ties=ties)
 for name in ['direct','curves','qp','qp_mean']:
  for t in read(name):
   ks=scopes[t['scope'],t['cfg']]
   if 'seq'in t:
    ks=[k for k in ks if cases[paths[k][0],]['seq']==t['seq']];assert len(ks)==1
   result=[curve(t['trial'],t['ref'],s,int(t.get('qp',0)))for s in ks]
   for a in led.BD:same(t[a],stats.mean(x[a]for x in result))
   if 'wins'in t:assert all(int(t[a])==sum(x[a]for x in result)for a in ['wins','ties'])
  print(name,'verified')
 d=index('direct','trial','ref','scope','cfg')
 for t in read('decomp'):
  a=t['name'];c=t['cfg'];w=t['scope']
  for k,u,v in [('solo',a,'Current'),('same_header',a,'Empty'),('last_Full','Full','Full-'+a),('last_Q','Q','Q-'+a),('remove','Full-'+a,'Full'),('add_N','N+'+a,'N')]:
   same(t[k],0 if a=='Q12'else d[u,v,w,c]['bd_611_pct'])
 f=index('family_by_case','k','f')
 for q in read('access'):
  keys=[k for (k,),t in cases.items()if t['window']=='main'and t['cfg']==q['cfg']]
  for s in ('call','loads','n','changes'):
   key='changed'if s=='changes'else s
   assert sum(int(f[k,q['f']][s])for k in keys)==int(q[key])
  if int(q['call']):same(q['avg'],int(q['loads'])/int(q['call']))
  else:assert int(q['f'])==12 and int(q['loads'])==0
 for q in read('resources'):
  sel=signals[q['name'],]['q'].split()
  sub=[t for t in read('access')if 'Q%02d'%int(t['f'])in sel and t['cfg']==q['cfg']]
  assert sum(int(t['loads'])for t in sub)==int(q['q_reads'])
  same(q['per_regular'],int(q['all_reads'])/int(q['regular']))
 sch=index('schedule','case','trial');obs=index('cpu','case','trial')
 assert set(sch)==set(obs)and len(sch)==2480
 v=collections.defaultdict(list);cores=collections.defaultdict(set)
 for i,t in obs.items():
  u=t['name'];k=t['case'];z=dict(Internal='Current',Previous='Full').get(u,u)
  assert all(t[a]==sch[i][a]for a in ['name','core','round'])
  assert t['frames']==cases[k,]['frames']and t['stream']==pts[z,k]['digest']and t['status']=='0'
  cores[k].add(t['core'])
  if int(t['round']):v[k,u].append(float(t['cpu']))
 assert len(cores)==16 and all(len(x)==1 for x in cores.values())
 assert all(len(q)==(8 if n in ['Current','Full','Empty']else 4)for (k,n),q in v.items())
 for t in read('timing'):
  ks=[k for k in cores if k.startswith(t['cfg'])]
  sec=lambda u:sum(stats.median(v[k,u])for k in ks)
  a,b=sec(t['trial']),sec(t['ref'])
  same(t['ratio'],100*a/b);same(t['delta_pp'],100*(a-b)/sec('Current'))
 assert len(read('native'))==7 and len(read('decode'))==224
 for t in read('decode'):assert t['stream']==pts[t['name'],t['case']]['digest'] and t['status']=='0'
 for t in read('macro'):assert (t['test']=='syntax')==(t['status']=='0')
 for q in read('key'):
  n=q['name'];c=q['cfg']
  if n=='Q12':assert float(q['time_pct'])==100;continue
  same(q['solo'],d[n,'Current','main',c]['bd_611_pct'])
  same(q['last_Full'],d['Full','Full-'+n,'main',c]['bd_611_pct'])
 print('OK: 53 modes, 3392 points, component BD-rates, resource counts, 2480 timed/warm-up records and release hashes.')
if __name__=='__main__':audit()
