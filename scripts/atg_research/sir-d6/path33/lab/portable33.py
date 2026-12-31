import csv,hashlib,io,sys,json,os
from pathlib import Path
from statistics import mean,median
from collections import defaultdict
root=Path(__file__).resolve().parents[2];r33=root/'path33';work33=r33/'work';tb33=r33/'tables';pub33=r33/'release'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def by(rows,f):
 out=defaultdict(list)
 for r in rows:out[f(r)].append(r)
 return out
def tab33(k):
 with (tb33/(k+'.csv')).open()as f:return list(csv.DictReader(f))
def save33(k,rows):
 v=list(rows);tmp=io.StringIO();d=csv.DictWriter(tmp,list(v[0]),lineterminator='\n');d.writeheader();d.writerows(v)
 target=tb33/(k+'.csv');scratch=target.with_suffix('.part')
 with scratch.open('w')as f:f.write(tmp.getvalue());f.flush();os.fsync(f.fileno())
 scratch.replace(target)
names=['Slim30','Byte30','Open30']
def check33():
 import time33
 sys.path.insert(0,str(root.parent/'e10-q2/ledger'))
 import ts_results_ledger as ledger
 ledger.self_test()
 frozen=pub33/'frozen.json'
 assert sha(frozen)=='5de4e0dd1d8e1ba963c370aa80b212a4730981b69e65e564d68f52528a90eed4'
 info=json.loads(frozen.read_text())
 for rel,h in info['files'].items():
  if Path(rel).suffix:assert sha(root/rel)==h,rel
 for r in tab33('compression'):
  k=r['label'];d=int(r['width'])
  old=(root/'path30/work'/(k+'.bin')).read_bytes()
  now=(work33/(k+'.bin')).read_bytes()
  pre=len(old)-d*int(r['old_words'])
  assert old[:pre]==now[:pre] and len(now)+14134==int(r['fixed'])
  lut=now[pre:pre+64];rows=now[pre+64:]
  def remap(i):
   if i<240:return i
   if i<256:return 240
   if i<384:return i+71
   if i<448:return 240+lut[i-384]
   if i<512:return i-185
   return i-57
  for i in range(int(r['old_words'])):
   a=remap(i)
   assert old[pre+i*d:pre+(i+1)*d]==rows[a*d:(a+1)*d]
  if k=='Slim30':
   ex=tab33('example')[0];values=[remap(int(ex['k'+str(j)]))for j in range(4)]
   assert values==[97,208,406,276]
   for j,r0 in enumerate(tab33('lanes')):
    fields=[((rows[4*a+j%4]>>(4*(j//4)))&15)-8 for a in values]
    assert fields==[int(r0['F'+str(l)])for l in range(4)]
    assert int(r0['F'])==64*sum(fields) and int(r0['gate'])==int(r0['gamma'])*sum(fields)
   assert sum(int(v['term'])for v in tab33('lanes'))==int(ex['sum'])==28869
 ref={(r['label'],r['cid']):r for r in tab33('source')}
 assert len(ref)==220
 native=tab33('native')
 assert len({(r['curve'],r['cid'])for r in native})==132 and sum(int(q['checked'])for q in native)==4272
 for r in native+tab33('timing'):
  k=r['curve'];u=ref[k,r['cid']]
  assert r['frames']==r['checked']==u['frames']and u['stream']==r['stream']
  assert r['app']==(u['decoder']if r['label']==k else info['files'][f'path33/work/{k}_Small/Read{k}'])
 assert len(tab33('negative'))==15 and all(r['frames']=='0'and int(r['code'])for r in tab33('negative'))
 assert len(tab33('proof_select'))==75 and len(tab33('proof_check'))==105
 qps=[22,27,32,37];points=by(ref.values(),lambda r:(r['cfg'],r['seq'],r['label']))
 curves=tab33('bd');qpsheet=tab33('qp')
 assert len(curves)==77 and len(qpsheet)==308
 split={(z['cfg'],z['seq'],z['label'],z['ref'],int(z['qp'])):z for z in qpsheet}
 def match(values,row):assert all(abs(values[c]-float(row[c]))<1e-10 for c in ledger.BD)
 for v in curves:
  cfg=v['cfg'];seq=v['seq'];rows={qp:dict(qp=qp,status='measured',test_record_status='pass',anchor_record_status='pass')for qp in qps}
  for n,item in [('anchor',v['ref']),('test',v['label'])]:
   pts=points[cfg,seq,item];assert sorted(int(r['qp'])for r in pts)==qps
   for r in pts:
    dest=rows[int(r['qp'])];dest[n+'_rate_kbps']=float(r['rate'])
    assert abs(int(r['bits'])*int(r['fps'])/int(r['frames'])/1000-float(r['rate']))<1e-9
    for c in 'yuv':dest[n+'_psnr_'+c+'_db']=float(r[c])
  x=list(rows.values());match(ledger.sequence_result(x),v)
  for j in qps:match(ledger.qp_result(x,j),split[cfg,seq,v['label'],v['ref'],j])
 C={'BasketballDrill','BQMall','PartyScene','RaceHorsesC'}
 for tag,data in [('bd_summary',curves),('qp_summary',qpsheet)]:
  for r in tab33(tag):
   z=[v for v in data if all(v.get(c)==r.get(c)for c in ('cfg','label','ref','qp'))and(r['scope']=='LB7'or (v['seq']in C)==r['scope'].endswith('C'))]
   assert len(z)==int(r['clips']);match({k:mean(float(v[k])for v in z)for k in ledger.BD},r)
 time33.summary(False)
 print('verified all address vectors, example, 132 native results, 77 four-point curves, 308 QP contributions, 432 timing records and unit efficiency')
if __name__=='__main__':check33()
