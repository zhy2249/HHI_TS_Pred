"""Read-only verification of the exported ablation tables, data split and model equivalence."""
from pathlib import Path
import hashlib,statistics as st,json,csv,sys,math,itertools,collections as cc,re,zipfile
root=Path(__file__).resolve().parents[1];lab=root/'lab';meta=root/'metadata';tables=root/'tables'
sys.path.insert(0,str(root/'ledger'))
import ts_results_ledger as led
def rows(n,p=tables):return list(csv.DictReader((p/(n+'.csv')).open(encoding='utf-8-sig')))
def ix(seq,*keys):
 a={tuple(t[k]for k in keys):t for t in seq};assert len(a)==len(seq)
 return a
def close(a,b):
 assert math.isclose(float(a),float(b),abs_tol=1e-8,rel_tol=1e-10),(a,b)
def eq(r,t):
 for n in led.BD:close(r[n],t[n])
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def weight(v,n):
 s=v.read_text()
 a=re.search(r' '+n+r'\[\d+\]\[\d+\] = \{\n(.*?)\n\};',s,re.S)
 assert a,n
 z=[list(map(int,re.findall(r'-?\d+',q))) for q in a[1].splitlines()]
 raw=[]
 for q in z:
  assert len(q) in (32,64)
  if len(q)==64:raw.append(q)
  else:raw.append([k&15 for k in q]+[k>>4 for k in q])
 return raw
def load(g,i):
 f=root/'models'/(str(g)+'_'+str(i)+'.inl')
 if g==1:return weight(f,'vrm')
 if g==2:return weight(f,'w1')
 return weight(f,'joint4')+weight(f,'joint8')
def definitions():
 p=rows('protocol',meta);defs=ix(p,'group','code')
 assert len(defs)==len(set(q['identity']for q in p))==len(set(q['run']for q in p))==177
 values=rows('cases');assert cc.Counter(v['role']for v in values)=={'fit':32,'dev':7,'test':16}
 for t,q in itertools.combinations(values,2):
  if t['role']==q['role']or t['seq']!=q['seq']:continue
  assert max(int(q['start']),int(t['start']))>=min(int(r['start'])+int(r['frames'])for r in [t,q])
 for split,size in [('fit',96),('dev',21),('test',48)]:
  r=rows('trace_'+split)
  assert len(r)==size and len(ix(r,'case','group'))==size
  for q in r:assert q['raw']==next(t['sha256']for t in values if t['case']==q['case']and t['role']==split)
  if split=='test':assert all(t['origin']=='archived'for t in r)
 freeze=rows('table_bits',meta);assert len(freeze)==791
 for g in (1,2,3):
  ss=json.loads((meta/f'G{g}.frozen.json').read_text())
  for f,sig in ss.items():assert sha(root/'models'/f)==sig
  spec=sorted([r for r in freeze if int(r['group'])==g],key=lambda t:int(t['array_index'])+(292 if t['array']=='fullScore'else 0))
  keep={};models={}
  for line in (meta/f'{g}_restriction.txt').read_text().splitlines():
   x,*m=map(int,line.split());keep[x]=m;model=load(g,x);models[x]=model
   assert len(m)==len(model)==len(spec)
   for j,row in enumerate(model):
    if x!=70:
     t=defs[str(g),str(x)]['title']
     allowed={'B'} if x==50 else set(t+'B')
     expected=sum(1<<b for b in range(6)if set(spec[j][f'b{b}'].split('@')[-1])<=allowed)
     assert m[j]==expected
    for a0 in range(64):assert row[a0]==row[a0&m[j]],(g,x,j,a0)
  if g==2:
   plan=json.loads((meta/'C0.json').read_text())['models']
   for j,v in enumerate(spec):
    parent=plan.get(v['family'],50)
    assert keep[70][j]==keep[parent][j]and models[70][j]==models[parent][j]
 print('177 registered modes, 55 source windows, 165 trace identities and all 64 addresses per table verified.')
 return defs
def check(pr,partial):
 pts=rows('points');assert len(pts)==2832
 old=ix([r for r in rows('m1points',meta)if r['anchor']=='ref'and r['variant'] in ('prod1','prod2','prod3')],'case','variant')
 raw=ix(pts,'case','run');src=ix(rows('catalog',meta),'case');assert len(old)==48 and len(src)==16
 for r in pts:
  k,g,i=r['case'],r['group'],int(r['id']);unit=pr[g,str(i)];o=old[k,'prod'+g];c=src[k,]
  assert c['config']==r['cfg'] and c['sequence']==r['seq'] and o['anchor_sha256']==c['source']==r['reference']
  assert r['sps']==unit['identity']and r['scope']==unit['active']and r['run']==unit['run']
  assert int(r['bits'])-int(r['ref_bits'])==8*(int(r['file_bytes'])-int(o['anchor_file_bytes']))
  assert int(r['signal_bits'])==(48 if r['seq']=='Johnny'and r['cfg']=='RA'else 24)
  assert int(o['anchor_bits'])==int(r['ref_bits'])
  for v in 'yuv':close(r['test_psnr_'+v+'_db'],c[v]);close(r['anchor_psnr_'+v+'_db'],c[v])
  if not i:assert r['bits']==o['test_bits']and r['stream']==o['test_sha256']
  if i==2:assert r['bits']==raw[k,'G'+g+'_O02']['bits']
  if int(r['applied'])==0:assert int(r['bits'])-int(r['ref_bits'])==int(r['signal_bits'])
 print('Original M1 matched all 48 streams. 2,832 direct points checked.')
 led.self_test()
 keys=['cfg','candidate','ref'];means=ix(rows('results'),*keys);curves=ix(rows('curves'),*keys,'seq');qp=ix(rows('qp'),*keys,'seq','qp')
 assert len(means)==908 and len(curves)==1816 and len(qp)==7264
 for k,r in means.items():
  cfg,n,b=k;films=[]
  for title in ('BQMall','Johnny'):
   arr=[]
   for q in ['22','27','32','37']:
    case=next(t for t in src.values()if t['config']==cfg and t['sequence']==title and t['qp']==q)
    t=raw[case['case'],n];ref=raw[case['case'],b]if b!='Current'else None
    a=dict(qp=int(q),status='measured',anchor_record_status='pass',test_record_status='pass')
    for m1,pre in [(int(t['bits']),'test'),(int(t['ref_bits']if not ref else ref['bits']),'anchor')]:
     a[pre+'_rate_kbps']=m1*int(case['fps'])/(int(case['frames'])*1000)
     for e in 'yuv':a[pre+'_psnr_'+e+'_db']=float(case[e])
    arr.append(a)
   y=led.sequence_result(arr);t0=curves[(*k,title)];assert y['status']=='complete';eq(t0,y);films.append(y)
   for pt in arr:eq(qp[(*k,title,str(pt['qp']))],led.qp_result(arr,pt['qp']))
  for col in led.BD:close(r[col],st.mean(t[col]for t in films))
 print('1,816 four-QP curves, 908 aggregates and 7,264 QP substitutions verified.')
 if partial:return
 checks=rows('reconstruction');assert len(checks)==2*len({r['method']for r in checks})
 for c in set(t['case']for t in checks):
  images={a['recon']for a in checks if a['case']==c}
  assert len(images)==1 and len(next(iter(images)))==64
 assert len(rows('native'))==14 and len(rows('rejected'))==5
 time=rows('timing');assert len(time)==4608 and sum(int(r['verified'])for r in time)==149760
 got=set();tokens=cc.defaultdict(list)
 for r in time:
  k=r['case'];n=r['method']
  assert r['status']=='0' and src[k,]['frames']==r['verified']
  if n not in ('Current','off'):
   assert r['stream']==raw[k,n]['stream'];got.add((k,n))
  else:assert r['stream']==src[k,]['source']
  if r['round']!='warm' and not (n=='Current'and r['round'].startswith('Q')):tokens[k,n].append(float(r['cpu']))
 assert got==set(raw)
 y=rows('clock_points');assert len(y)==16*179
 for r in y:
  t=tokens[r['case'],r['method']]
  assert len(t)==int(r['rounds'])
  close(st.median(t),r['cpu'])
  close(float(r['cpu'])/float(r['ref_cpu'])*100,r['ratio_pct'])
 clock=ix(rows('clock_summary'),'cfg','method')
 for k,v in clock.items():
  part=[r for r in y if (r['cfg'],r['method'])==k];assert len(part)==8
  for a,b in [('ratio_pct','ref_cpu'),('vs_A8_pct','A8_cpu')]:close(v[a],100*sum(float(t['cpu'])for t in part)/sum(float(t[b])for t in part))
 for fn,count in [('families',120),('bundles',48),('restricted',66)]:
  data=rows(fn);assert len(data)==count
  for a in data:
   c=a['cfg'];g=a['group'];base='G'+g+'_A8'
   if fn=='families':
    close(a['solo_bd_611_pct'],means[c,a['only'],'Current']['bd_611_pct'])
    close(a['loss_bd_611_pct'],means[c,a['without'],base]['bd_611_pct'])
    close(a['solo_cpu_pct'],clock[c,a['only']]['ratio_pct'])
    close(a['off_vs_A8_time'],clock[c,a['without']]['vs_A8_pct'])
   else:
    close(a['bd_611_pct'],means[c,a['run'],'Current']['bd_611_pct'])
    close(a['time_pct'],clock[c,a['run']]['ratio_pct'])
 print('Native coverage, reconstruction, 149,760 timing frames and principal result tables verified.')
if __name__=='__main__':check(definitions(),'--partial'in sys.argv)
