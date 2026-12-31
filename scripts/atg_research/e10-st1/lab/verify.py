"""Recompute all ST1 tables and release checks from exported records. No source video needed."""
from pathlib import Path
import hashlib, csv, sys, json, statistics, math, collections, itertools, zipfile
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'ledger'))
import ts_results_ledger as ledger
def read(name,base='tables'):
 return list(csv.DictReader((root/base/(name+'.csv')).open(encoding='utf-8-sig')))
def digest(path):
 h=hashlib.sha256()
 with path.open('rb') as fd:
  for block in iter(lambda:fd.read(1024*1024),b''):h.update(block)
 return h.hexdigest()
def group(rr,*k):
 d=collections.defaultdict(list)
 for r in rr:d[tuple(r[x]for x in k)].append(r)
 return d
def keyed(rr,*k):
 d=group(rr,*k)
 assert all(len(v)==1 for v in d.values())
 return {j:t[0]for j,t in d.items()}
def close(a,b):
 assert math.isclose(float(a),float(b),rel_tol=1e-10,abs_tol=1e-8),(a,b)
def eq(a,b):
 for k in ledger.BD:close(a[k],b[k])
def verify(partial=False):
 assert __debug__,'No -O'
 ledger.self_test()
 lock=json.loads((root/'metadata/selection.json').read_text())
 assert digest(root/'metadata/selection.json')=='1a4be31f3bf78f4951c9870f169ecb40618c65d7069c6bbdab64203e7a2b11d0'
 for n,h in lock['weights'].items():assert digest(root/'models'/(n+'.txt'))==h
 assert lock['data']==digest(root/'tables/dev_points.csv')and lock['ranking']==digest(root/'tables/dev_rank.csv')and lock['plan']==digest(root/'plan.md')
 cases=read('cases')
 assert collections.Counter(x['role']for x in cases)=={'fit':32,'dev':7,'test':16}
 for x,y in itertools.combinations(cases,2):
  if x['seq']==y['seq']and x['role']!=y['role']:
   start,end=lambda r:int(r['start']),lambda r:int(r['start'])+int(r['frames'])
   assert max(start(x),start(y))>=min(end(x),end(y)),(x['case'],y['case'])
 ref=keyed(read('catalog','metadata'),'case')
 assert {q['case']for q in cases if q['role']=='test'}=={k[0] for k in ref}
 methods=keyed(read('methods'),'method')
 raw=group(read('dev_points'),'cfg','method')
 assert len(raw)==480 and sum(map(len,raw.values()))==1680
 for c,selected in lock['chosen'].items():
  rows=[r for r in read('dev_rank')if r['cfg']==c]
  assert len(rows)==228 and len(selected)==6
  for r in rows:
   a=raw[c,r['method']]
   assert a and all(q['role']=='dev' for q in a)
   for b in a:close(b['saving'],100*(1-int(b['bits'])/int(b['ref_bits'])))
   v=statistics.mean(float(q['saving'])for q in a)
   l=min(statistics.mean(float(x['saving'])for x in zz)for zz in group(a,'seq').values())
   stable=int(l>0 and sum(float(q['saving'])>0 for q in a)>=len(a)-1)
   close(v,r['avg']);close(l,r['worst_title']);assert stable==int(r['stable'])
  order=sorted(rows,key=lambda x:(-int(x['stable']),-float(x['avg']),-float(x['worst_title']),int(x['group']),int(x['scope'])))
  assert rows==order and selected==[[int(r['group']),int(r['scope'])]for r in rows[:6]]
  assert {r['method']for r in rows if r['selected']=='1'}=={r['method']for r in read('shortlist')if r['cfg']==c}
 print('Frozen training, case split and two independent development rankings OK')
 dec=keyed(read('decoded'),'case','method')
 assert len(dec)==304 and sum(int(q['md5'])for q in dec.values())==9880
 pts=read('points'); assert len(pts)==288
 curves=keyed(read('curves'),'cfg','method','seq');qp=keyed(read('qp'),'cfg','method','seq','qp')
 axes=group(pts,'cfg','method','seq')
 assert axes.keys()==curves.keys()and len(axes)==72
 for z in pts:
  k=z['case'];n=z['method'];master=ref[k,]
  assert z['reference']==master['source']==dec[k,'Current']['stream']
  assert z['stream']==dec[k,n]['stream'] and z['recon']==dec[k,'Current']['recon']==dec[k,n]['recon']
  assert z['decoder']==dec[k,n]['binary'] and int(z['md5'])==int(master['frames'])
  assert z['marker'].upper()==methods[n,]['sps'].upper() and z['cfg'] in methods[n,]['configs'].split('+')
  assert z['status']=='measured' and z['test_record_status']==z['anchor_record_status']=='pass'
  assert int(z['anchor_bits'])-int(z['test_bits'])==int(z['vcl_save'])-int(z['signal'])
  z['qp']=int(z['qp'])
  for who in ('anchor','test'):
   for v in ('rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db'):
    f=who+'_'+v;z[f]=float(z[f])
   for c in 'yuv':close(z[who+'_psnr_'+c+'_db'],master[c])
   close(z[who+'_rate_kbps'],int(z[who+'_bits'])*int(master['fps'])/(1000*int(master['frames'])))
 for idx,arr in axes.items():
  arr.sort(key=lambda t:t['qp'])
  assert [i['qp']for i in arr]==[22,27,32,37]
  eq(curves[idx],ledger.sequence_result(arr))
  for z in arr:eq(qp[(*idx,str(z['qp']))],ledger.qp_result(arr,z['qp']))
 count=0
 for t in read('mean'):
  a=[curves[t['cfg'],t['method'],seq] for seq in ('BQMall','Johnny')]
  for f in ledger.BD:close(t[f],statistics.mean(float(q[f])for q in a))
  count+=1
 assert count==36
 print('304 bitstreams, 9,880 decoded frames, 72 four-point curves and 288 QP diagnostics OK')
 fam=group(read('family_points'),'case','method')
 assert len(fam)==288
 for z in read('account'):
  ls=fam[z['case'],z['method']]
  assert {int(q['family'])for q in ls}==set(range(20))and len(ls)==20
  for row in ls:
   g=int(row['family']);a=int(z['scope'])
   if a!=-1 and a!=g and not(a==20 and g<=1):
    assert int(row['applied'])==float(row['local_bits'])==0
   close(float(row['I_pct'])+float(row['inter_pct']),row['local_pct'])
  close(sum(float(q['local_bits'])for q in ls),z['local_price'])
  close(sum(float(q['price_bits'])for q in ls),z['full_price'])
  close(float(z['local_price'])+float(z['externality'])+float(z['round_end_escape'])-float(z['head']),int(z['ref_bits'])-int(z['bits']))
 family=keyed(read('families'),'cfg','method','family')
 assert len(family)==480
 for k,arr in group((q for q in read('family_points') if q['scope']=='-1'),'cfg','method','family').items():
  assert len(arr)==8
  for h in ('price_pct','local_pct','I_pct','inter_pct'):close(family[k][h],statistics.mean(float(q[h])for q in arr))
 print('5,760 family rows, scope restrictions and 288 stream balances OK')
 if partial:return
 runs=group(read('clock_rounds'),'case','method')
 points=keyed(read('clock_point'),'case','method')
 assert len(runs)==len(points)==320
 for (k,n),a in runs.items():
  assert sorted([int(x['round'])for x in a])==list(range(5))
  assert {x['core']for x in a}=={points[k,'Current']['core']}
  assert all(x['status']=='0'and x['stream']==dec[k,'Current'if n=='off'else n]['stream']and x['md5']==ref[k,]['frames'] for x in a)
  med=statistics.median(float(x['cpu'])for x in a if int(x['round']))
  close(points[k,n]['cpu'],med)
  close(points[k,n]['ratio_pct'],100*med/float(points[k,'Current']['cpu']))
 for s in read('clock_summary'):
  ls=[x for x in points.values() if x['config']==s['cfg']and x['method']==s['method']]
  assert len(ls)==8
  close(s['ratio_pct'],100*sum(float(q['cpu'])for q in ls)/sum(float(q['cur_cpu'])for q in ls))
 assert len(read('audit'))==288 and len(read('access'))==36 and len(read('negative'))==5
 nat=keyed(read('native')+read('clean'),'config','method')
 assert len(nat)==25
 for (c,n),r in nat.items():assert r['recon']==nat[c,'Current']['recon']
 assert nat['LB','Current']['stream']==nat['LB','off']['stream']and nat['LB','H']['stream']==nat['LB','clean-H']['stream']
 print('1,600 timing runs, 288 instrumented decodes, 25 native encodes and negative tests OK')
if __name__=='__main__':verify('--partial'in sys.argv)
