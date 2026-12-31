"""Run from the unpacked study kit, python3 -B recheck.py, no input streams required."""
from pathlib import Path
import csv,sys,hashlib,zipfile,statistics,json
from collections import defaultdict
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base/'ledger'))
import ts_results_ledger as bd
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(name):
 with (base/'tables'/(name+'.csv')).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def eq(a,b):assert abs(float(a)-float(b))<1e-8,(a,b)
def unique(records,*keys):
 d={tuple(t[k]for k in keys):t for t in records}
 assert len(d)==len(records)
 return d
if not __debug__:raise SystemExit("Please use Python without -O")
for line in (base/'sha256.txt').read_text().splitlines():
 sig,n=line.split('  ',1);assert sha(base/n)==sig,n
bd.self_test()
versions=read('programs')
zips=[t for t in versions if t['variant']=='source']
assert len(zips)==3
for t in zips:
 src=base/t['name'];assert sha(src)==t['sha256']
 with zipfile.ZipFile(src)as z:
  assert not z.testzip()and all(k.startswith('source/')for k in z.namelist())
  for r in read('changes'):
   if t['name']=='ER1-'+r['model']+'-source.zip':assert r['after']==hashlib.sha256(z.read(r['path'])).hexdigest()
for t in read('banks'):
 assert sha(base/'study'/t['bank']/(t['stage']+'.json'))==t['sha256']
for t in read('fixed_training'):
 assert sha(base/'models'/(('legacy' if t['stage']=='H'else'bvi')+t['group']+'.inl'))==t['model']
assert len(read('banks'))==42 and len(read('fixed_training'))==6
print('Verified 3 source archives, 42 learned functions and 6 sets of weights.')
pts=read('points');ref=unique(pts,'method','case');idx=unique(pts,'method','cfg','title','qp')
catalog=unique(read('catalog'),'case')
for r in pts:
 key=r['case'];u=catalog[key,]
 assert r['source']==u['source']and r['frames']==u['frames']and r['qp']==u['qp']and r['title']==u['sequence']and r['cfg']==u['config']
 for field in 'yuv':eq(u[field],r[field])
 for p in ('','ref_'):eq(r[p+'rate'],int(r[p+'bits'])*int(u['fps'])/1000/int(u['frames']))
assert len(ref)==1584 and len(catalog)==16
qr=unique(read('qp'),'cfg','candidate','reference','title','qp')
cr=unique(read('curves'),'cfg','candidate','reference','title')
mr=unique(read('qp_mean'),'cfg','candidate','reference','qp')
expected=unique(read('summary'),'cfg','candidate','reference')
assert (len(qr),len(cr),len(mr),len(expected))==(6672,1668,3336,834)
for (c,m,h),row in expected.items():
 sub=[];qmean=defaultdict(list);diff=[]
 for s in ('BQMall','Johnny'):
  curve=[];raw=[]
  for qp in ('22','27','32','37'):
   point=dict(qp=int(qp),status='measured',test_record_status='pass',anchor_record_status='pass')
   stripped=point.copy()
   a=idx[m,c,s,qp];p=a if h=='Current'else idx[h,c,s,qp]
   assert a['case']==p['case']
   for tag,q in [('test',a),('anchor',p)]:
    k='ref_'if tag=='anchor'and h=='Current'else''
    point[tag+'_rate_kbps']=float(q[k+'rate'])
    stripped[tag+'_rate_kbps']=float(q[k+'rate'])*(1-(0 if k else int(q['header_bits']))/int(q[k+'bits']))
    for z in 'yuv':point[tag+'_psnr_'+z+'_db']=stripped[tag+'_psnr_'+z+'_db']=float(q[z])
   delta=100*(int(a['bits'])/int(p[k+'bits'])-1)
   eq(qr[c,m,h,s,qp]['delta_pct'],delta)
   curve.append(point);raw.append(stripped);diff.append(delta)
  result=bd.sequence_result(curve);assert result['status']=='complete'and not result['imputed_points']
  result['header_free']=bd.sequence_result(raw)['bd_611_pct']
  sub.append(result)
  for field in (*bd.BD,'header_free'):eq(result[field],cr[c,m,h,s][field])
  eq(result['bd_611_pct'],row[s])
  for point in curve:
   q=point['qp'];u=bd.qp_result(curve,q);assert not u['calculation_error']
   for field in bd.BD:eq(u[field],qr[c,m,h,s,str(q)][field])
   qmean[str(q)].append(u)
 for q,items in qmean.items():
  for f in bd.BD:eq(statistics.mean(u[f]for u in items),mr[c,m,h,q][f])
 for field in (*bd.BD,'header_free'):eq(statistics.mean(u[field]for u in sub),row[field])
 eq(sum(t<0 for t in diff),row['wins']);eq(max(diff),row['worst'])
print('Verified 1,584 actual points including 96 historical, 834 direct comparisons, 1,668 curves and 6,672 QP substitutions.')
v=read('verified');times=read('timings');natives=read('native')
assert (len(v),len(times),len(natives),len(read('small_image')),len(read('recon')))==(1152,3904,12,16,78)
assert all(t['verified']=='exact-stream-and-recon'for t in natives)
assert all(int(t['status'])!=0 for t in read('reject'))and read('small_checks')[0]['negative']=='R2-rejected'
apps={q['sha256']for q in versions}
seen=set();cores={};samples=defaultdict(list)
for rows in (v,times,read('recon')):
 for u in rows:
  k,m=u['case'],u['method'];w=catalog[k,];src='R3_six'if m=='Slim_six'else m
  assert u['status']=='0'and u['verified']==w['frames']and u['app']in apps
  if m in ('Current','fallback','off'):assert u['stream']==w['source']
  else:
   assert ref[src,k]['digest']==u['stream']
   seen.add((src,k))
  if rows is times:
   assert cores.setdefault(k,u['core'])==u['core']
   if u['round']!='W':samples[m,k].append(float(u['cpu']))
assert seen=={k for k,q in ref.items()if q['stage']!='PRE'}and len(seen)==1488
for q in read('small_image'):
 assert q['stream']==ref['R3_six',q['case']]['digest']and q['md5']==catalog[q['case'],]['frames']
tpoints=read('clock_points')
for t in tpoints:
 k,m=t['case'],t['method']
 assert m=='Current'or len(samples[m,k])==int(t['rounds'])
 refTime=statistics.median(samples['Current',k]);now=statistics.median(samples[m,k])
 eq(t['cpu'],now);eq(t['ref'],refTime);eq(t['ratio'],100*now/refTime)
for t in read('timing'):
 cluster=[z for z in tpoints if all(t[i]==z[i]for i in ('cfg','method'))]
 assert len(cluster)==8
 eq(t['ratio'],100*sum(float(j['cpu'])for j in cluster)/sum(float(j['ref'])for j in cluster))
 eq(t['peak'],max(float(j['ratio'])for j in cluster))
assert len(read('overview'))==99 and len(read('timing'))==152
print('Verified 3,904 timing entries, 1,488 new candidate streams covered by decoder reports and 12 native encode controls.')
