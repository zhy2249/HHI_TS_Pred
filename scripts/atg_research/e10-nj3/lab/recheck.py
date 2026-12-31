#!/usr/bin/env python3
"""Independent NJ3 delivery audit using Python and the project's BD-rate functions."""
import csv,hashlib,statistics as stats,sys,math,itertools
from pathlib import Path
from functools import lru_cache
from collections import defaultdict
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base/'ledger'))
import ts_results_ledger as led
def read(s):
 with (base/'csv'/(s+'.csv')).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def index(name,*cols):
 a=read(name);z={tuple(r[c]for c in cols):r for r in a}
 assert len(a)==len(z),name
 return z
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def audit():
 if not __debug__:raise SystemExit('Run without -O')
 for s in (base/'SHA256SUMS').read_text().splitlines():
  hx,k=s.split('  ',1);assert hx==sha(base/k),k
 led.self_test()
 roles=defaultdict(set);src=set();train=set();events=retained=0
 for a in read('bvi'):
  roles[a['role']].add(a['seq']);src.add(a['stream']);train.add(a['case'])
  events+=int(a['count']);retained+=int(a['kept'])
 assert len(src)==len(train)==137 and len(roles['screen'])==23 and len(roles['bvi_check'])==6 and not roles['screen']&roles['bvi_check']
 assert (events,retained)==(80404201,19573840)
 cases={x['case']:x for x in read('cases')}
 assert len(cases)==64 and not {x['source']for x in cases.values()}&src
 assert not ({x['seq']for x in cases.values()}&(roles['screen']|roles['bvi_check']))
 for x in read('repeat'):assert x['original']==x['repeat']==sha(base/'models'/x['model'])
 for x in read('collector_check'):assert x['matched']=='1'
 regs=index('register','id');cat=index('catalog','name')
 assert len(regs)==1753 and len(cat)==454 and len(set(x['sps']for x in cat.values()))==454
 for x in read('switch'):
  t=cat[x['actual'],];assert (x['mode'],x['number'],x['sps'])==(t['id'],t['number'],t['sps'])
 banks={x['bank']:x for x in read('banks')}
 assert len(banks)==79
 for j,q in banks.items():
  path=base/'models'/q['file']
  assert sha(path)==q['sha']
  data=[list(map(int,z.split()))for z in path.read_text().splitlines()]
  f,k,b,n=data[0]
  assert n==len(data)-1==int(q['n']) and k==int(q['cap']) and b==int(q['bits'])
  assert n<=[0,0,30,22,18,8,70][f] and 0<k<=n
  assert n*b*8==int(q['weight_B']) and n==len({r[0]for r in data[1:]})
  assert all(len(z)==71 and min(z[7:])>=0 and max(z[7:])<2**b and set(z[1:5])<={-2,-1,0,1,2}for z in data[1:])
  if 'Alone'in q['file']or 'Private'in q['file']:assert int(q['shared'])==0
  if f==6 and q['variant']in ('History','Limit','Bound','Max'):assert all(j<=k for j,k in zip(map(int,q['active'].split()),[26,22,22]))
 for x in read('modes'):
  u=cat[x['name'],];assert x['n']==u['n26']
  assert int(u['tables'])==int(x['n'])+56*int(x['scope1']!='0')+150*int(x['Q'])<=354
  if x['role']in ('single','subset'):assert u['number']in {s[0]for s in regs}
  assert set(x['route'].split())<=set(banks)|{'0','1','2'}
 curves=defaultdict(list);scope=defaultdict(list)
 for k,x in cases.items():
  key=k.rsplit('_q',1)[0];curves[key].append(k)
  for name in [x['window'],*x['pools'].split()]:
   t=scope[name,x['cfg']]
   if key not in t:t.append(key)
 assert all(sorted(int(cases[k]['qp'])for k in ks)==[22,27,32,37]for ks in curves.values())
 pts=index('points','name','case');nc=len(pts);assert nc==26496
 assert sum(bool(x['matched'])for x in pts.values())==1632
 diag=index('diagpoints','name','case');assert len(diag)==1152
 pts.update(diag)
 for (name,k),t in pts.items():
  x=cases[k];assert all(t[field]==x[field]for field in ['source','ref_bits','ref_rate','cfg','seq','window','qp','frames','y','u','v'])
  assert abs(float(t['rate'])-int(t['bits'])*int(t['fps'])/int(t['frames'])/1000)<1.e-7
  assert t['header']in ('24','48')
 for k,x in cases.items():pts['Current',k]=dict(x,rate=x['ref_rate'],bits=x['ref_bits'],digest=x['source'])
 @lru_cache(None)
 def curve(u,v,key):
  a=[];wins=ties=0
  for k in curves[key]:
   t=dict(qp=int(cases[k]['qp']),test_record_status='pass',anchor_record_status='pass',status='measured')
   for p,s in [('test',u),('anchor',v)]:
    r=pts[s,k];t[p+'_rate_kbps']=float(r['rate'])
    for i in 'yuv':t[p+'_psnr_'+i+'_db']=float(r[i])
   a.append(t);l=int(pts[u,k]['bits']);h=int(pts[v,k]['bits']);wins+=l<h;ties+=l==h
  r=led.sequence_result(a)
  assert r['status']=='complete'and not r['imputed_points']
  return dict(**{i:r[i]for i in led.BD},wins=wins,ties=ties)
 for k in ['curves','direct','extended','comparisons','factor']:
  for q in read(k):
   label=q.get('group',q.get('range',q.get('window')))
   keys=scope[label,q.get('cfg',label[:2])]
   if k=='curves':keys=[a for a in keys if cases[curves[a][0]]['seq']==q['seq']];assert len(keys)==1
   rr=[curve(q['trial'],q['ref'],x)for x in keys]
   for a in led.BD:assert abs(float(q[a])-stats.mean(r[a]for r in rr))<1.e-9,(k,q)
   for a in ['wins','ties']:assert sum(r[a]for r in rr)==int(q[a])
  print(k,'OK',flush=True)
 shares=defaultdict(float)
 for x in read('shares'):shares[x['f'],x['variant'],x['scope'],x['cfg']]+=float(x['benefit'])*(-1 if x['part']=='all'else 1)
 assert max(map(abs,shares.values()))<1e-10
 uses=index('uses','case','id','atom'); routes=index('modes','name')
 for q in read('activity'):
  c=q['cfg'];w=q['scope']
  ks=[k for k,r in cases.items()if r['cfg']==c and (r['window']==w or w in r['pools'].split())]
  rt=routes[q['name'],]['route'].split()
  ev=[uses[k,rt[i],str(i)]for k in ks for i in range(4,20)if rt[i]!='0']
  assert int(q['loads'])==sum(int(x['loads'])for x in ev)
  assert int(q['relevant'])==sum(int(x['events'])for x in ev)
  assert int(q['peak'])==max(int(x['peak'])for x in ev)
 for trial,evs in itertools.groupby(read('examples'),key=lambda a:a['name']):
  events0=list(evs);x=events0[0];raw=int(x['raw']);total=0
  for a in events0:
   q=banks[a['bank']];z=[int(t)for t in (base/'models'/q['file']).read_text().splitlines()[1+int(a['order'])].split()]
   v=(z[7+int(a['address'])]-z[6])*z[5]*z[int(a['t'])]
   assert v==int(a['contrib']);total+=v
  assert total==int(x['delta']) and max(0,min(384,total+194))//4==int(x['odds'])
  xx=(2*raw+1)*int(x['num']);yy=(1023-2*raw)*int(x['den'])
  assert (xx<<9)//(xx+yy)==int(x['prediction'])
 for name in ('decode','cpu','cpu_opt'):
  data=read(name)
  if name=='decode':assert len(data)==1120 and sum(bool(t['recon'])for t in data)==20
  else:assert len(data)==(5088 if name=='cpu' else 400)
  group=defaultdict(list);core=defaultdict(set)
  for q in data:
   u=q['name'].split(':')[-1];k=q['case']
   assert q['status']=='0'and q['stream']==pts[u,k]['digest']
   if name=='decode':continue
   assert q['frames']==cases[k]['frames'];core[k].add(q['core'])
   if q['round']!='0':group[q['block'],q['name'],k].append(float(q['cpu']))
  if name=='decode':continue
  assert len(core)==16 and all(len(x)==1 for x in core.values())
  for q in read('timing'if name=='cpu'else'timing_opt'):
   keys=[k for k in core if cases[k]['cfg']==q['cfg']];assert len(keys)==8
   def dur(u):return sum(stats.median(group[q['block'],u,k])for k in keys)
   assert abs(dur(q['trial'])/dur(q['ref'])*100-float(q['pct']))<1e-8
 assert all(r['status']=='0'for r in read('off'))
 assert {x['target']for x in read('rebuild')}=={'EncoderApp','DecoderApp','DecoderAnalyserApp','CabacTraining','SEIRemovalApp','parcat'}
 print('OK. 29 BVI-DVC sources, 79 fitted banks, 454 modes, 26496 primary + 1152 diagnostic replay points, decoder records, timings and file hashes.')
if __name__=='__main__':audit()
