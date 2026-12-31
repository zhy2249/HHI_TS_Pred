import sys,re,hashlib,csv,os,json
from pathlib import Path as P
from ts_results_ledger import BD,sequence_result,self_test
self_test()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def read(f):return list(csv.DictReader(f.open()))
d=P('../../docs/experiments'); t=d/'results/atg_e10_additive_20261219'
for p in (t/'README.md',d/'atg_e10/08_additive.md',d/'README.md',d/'atg_e10/README.md',d/'results/README.md',d/'TS_Predictor_Experiment_Log.md',d/'TS_Predictor_Results_Ledger.md'):
 body=p.read_text()
 for dest in re.findall(r'\]\(([^)]+)\)',body):
  if p not in (t/'README.md',d/'atg_e10/08_additive.md') and not ('atg_e10_additive' in dest or '08_additive' in dest):continue
  assert (p.parent/dest).is_file(),(p,dest)
 assert not any(k in body for k in ['__NOT_READY__','REPLACE_ME','__TBD__'])
cat=json.loads((t/'catalog.json').read_text())
for n,v in cat['tables'].items():
 assert sha(t/n)==v['sha256'] and len(read(t/n))==v['rows']
assert len(cat['tables'])==16 and cat['sha256']==sha(P('../../../source.zip'))
points={(q['title'],q['name'],int(q['qp'])):q for q in read(t/'points.csv')}
assert len(points)==140
def check(row):
 t=row['title'];ref=row['reference'];m=row['method'];qp=row.get('replaced')
 inp=[]
 for j in [22,27,32,37]:
  e=dict(qp=j,status='measured',anchor_record_status='pass')
  for label,method in [('anchor',ref),('test',m if qp is None or int(qp)==j else ref)]:
   p=points[t,method,j]
   for name in ('rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db'):e[label+'_'+name]=float(p[name])
  inp.append(e)
 result=sequence_result(inp)
 assert result['status']=='complete' and all(abs(result[c]-float(row[c]))<1.e-8 for c in BD)
for f in ['curves.csv','qp.csv']:
 items=read(t/f)
 for k in items:check(k)
 print(f,len(items),'recomputed')
for f,n in [('ra',41),('lb',2),('probe',3)]:
 rr=read(t/(f+'.csv'))
 assert len({i['recon'] for i in rr})==1 and all(int(i['md5'])==n for i in rr)
print('marker, links, hashes and reconstruction OK')
