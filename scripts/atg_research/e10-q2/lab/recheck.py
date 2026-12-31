#!/usr/bin/env python3
"""Recheck NJ3-Q2 rates, timings and metadata. This is a file audit only."""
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
 assert len(signals)==len(index("modes","id"))==len(index("modes","sps"))==221
 assert signals['S-F',]['sps']=='0xB103'and signals['S-F',]['id']=='508'
 assert len(read("changes"))==7 and len(read("files"))==324
 banks=index('banks','id')
 for x in banks.values():
  assert hashlib.sha256((home/'models'/x["name"]).read_bytes()).hexdigest()==x['sha']
  assert int(x["weight_B"])==int(x["n"])*int(x["bits"])*8
 for rec in read("repeat"):assert rec["original"]==rec["repeat"] and rec["status"]=="0"
 for x in signals.values():
  parts=x["arms"].split()
  n,b=[0,326,122][int(x["scope"])],[0,12096,4736][int(x["scope"])]
  for j,k in enumerate(("n06","n14")):
   v=parts[j*4:j*4+4];active=set(v)-{"0"}
   assert len(active)<=1
   h=next(iter(active),"0")
   if h in ("0","1"):num=[10,18][j] if h=="1"else 0;wb=[8,4][j]
   else:
    a=banks[h,];wb=int(a["bits"]);assert int(a["f"])==2+j
    entries=(home/"models"/a["name"]).read_text().splitlines()[1:]
    num=sum(any(r!="0" and s!="0"for r,s in zip(v,z.split()[1:5]))for z in entries)
   assert num==int(x[k])
   n+=num;b+=num*wb*8
  assert n==int(x["n"]) and b==int(x["weight_B"])
 fit=read("inputs");screen={q['seq']for q in fit if q['role']=='screen'};dev={q['seq']for q in fit if q['role']=='bvi_check'}
 assert len(fit)==137 and len(screen)==23 and len(dev)==6 and not screen&dev
 assert not {q['seq']for q in read("cases")}&(screen|dev)
 assert not {q['source']for q in read("cases")}&{q['source']for q in fit}
 cases=index('cases','case');pts=index('points','name','case')
 assert len(cases)==64 and len(pts)==221*64 and len(read('proof'))==64
 paths=collections.defaultdict(list);scopes=collections.defaultdict(list)
 for (k,),q in cases.items():
  s=k.rsplit('_q',1)[0];paths[s].append(k)
  for w in [q['window'],*q['pools'].split()]:
   if s not in scopes[w,q['cfg']]:scopes[w,q['cfg']].append(s)
  assert pts['Current',k]['digest']==q['source']
 for r in read("proof"):
  assert r['matches']=='7' and r['n']=='221'and r['inverse']=='ok'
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
 for q in read('outside'):
  c=q['cfg'];r=collections.defaultdict(list)
  for s,ks in paths.items():
   z=cases[ks[0],];key=z['seq']
   if z['cfg']==c and key not in ('BQMall','Johnny'):r[key].append(curve(q['name'],q['ref'],s,0))
  assert len(r)==5 and sum(map(len,r.values()))==int(q['windows'])
  for a in led.BD:
   y=[stats.mean(i[a]for i in vals)for vals in r.values()]
   same(q[a],stats.mean(y))
   if a=='bd_611_pct':
    z=[stats.mean(y[:i]+y[i+1:])for i in range(len(y))]
    same(q['low'],min(z));same(q['high'],max(z));assert sum(j<0 for j in y)==int(q['wins'])
 for t in read('cost'):
  same(t['per_target'],int(t['reads'])/int(t['events']))
  same(t['per_regular'],int(t['reads'])/int(t['regular']))
 for t in read("joint"):
  for k,n,ref in [("pair_current","pair","Current"),("full_current","full","Current"),("full_delta","full","R-F"),("pair_delta","pair","R-Pair"),("in_full","full","Rest")]:
   same(t[k],d[t[n],ref,t['scope'],t['cfg']]['bd_611_pct'])
 names={q["alias"]:q["name"]for q in read("links")}
 for q in read("increment"):
  v=q["variant"]+'-';k=q["target"];y="06"if k=="14"else"14"
  for a,u,t in [('standalone',v+k,'Current'),('delta',v+k,'R-'+k),('after_other',v+'Pair',v+y),('last',v+'F',v+'No'+k),('alone_full',v+'Only'+k,'R-F'),('after_swap',v+'F',v+'Only'+y)]:
   same(q[a],0 if u not in names or t not in names else d[names[u],names[t],q["scope"],q["cfg"]]["bd_611_pct"])
 sch=index('schedule','case','serial');obs=index('cpu','case','serial')
 assert set(sch)==set(obs)and len(sch)==2336
 v=collections.defaultdict(list);cores=collections.defaultdict(set)
 guard=json.loads((home/'csv/guard.json').read_text())
 for i,t in obs.items():
  u=t['name'];k=t['case'];z='R-F' if u=='Previous' else u
  assert all(t[a]==sch[i][a]for a in ['name','core','round','block'])
  assert t['app']==guard[{'Previous':'old','Current':'anchor'}.get(u,'new')]
  assert t['frames']==cases[k,]['frames']and t['stream']==pts[z,k]['digest']and t['status']=='0'
  cores[k].add(t['core'])
  if int(t['round']):v[t['block'],k,u].append(float(t['cpu']))
 assert len(cores)==16 and all(len(x)==1 for x in cores.values())
 assert all(len(q)==(6 if block=='main' else 2)for (block,k,n),q in v.items())
 for t in read('timing'):
  ks=[k for k in cores if k.startswith(t['cfg'])]
  sec=lambda u:sum(stats.median(v[t['block'],k,u])for k in ks)
  a,b=sec(t['name']),sec(t['ref'])
  same(t['pct'],100*a/b);same(t['change_pp'],100*(a-b)/sec('Current'))
 assert len(read('native'))==9 and len(read('decode'))==636
 for t in read('decode'):assert t['stream']==pts[t['name'],t['case']]['digest'] and t['status']=='0'
 for t in read('macro'):assert (t['test']=='syntax')==(t['status']=='0')
 for q in read('key'):
  n=q['name'];c=q['cfg']
  same(q["main"],d[n,"Current","main",c]["bd_611_pct"])
  same(q["extended_delta"],d[n,q["ref"],"LB7" if c=="LB" else "RAC",c]["bd_611_pct"])
 print("Verified 221 identities, 14144 points, BD-rates, ablations, weights, resources and 2336 decoder records")
if __name__=='__main__':audit()
