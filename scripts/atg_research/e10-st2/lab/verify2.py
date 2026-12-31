"""Independent tabular checks for E10 ST2 r1. No encoder, decoder or video needed."""
import sys,json,csv,hashlib,statistics,math,collections,itertools,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'ledger'))
import ts_results_ledger as led
def rows(key,where='tables'):
 return list(csv.DictReader((root/where/(key+'.csv')).open(encoding='utf-8-sig')))
def dig(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def group(lst,*fields):
 out=collections.defaultdict(list)
 for t in lst:out[tuple(t[x]for x in fields)].append(t)
 return out
def by(lst,*fields):
 v=group(lst,*fields)
 assert all(len(q)==1 for q in v.values())
 return {k:l[0]for k,l in v.items()}
def same(x,y):
 assert math.isclose(float(x),float(y),abs_tol=1e-8,rel_tol=1e-10),(x,y)
def eq(a,b):
 for k in led.BD:same(a[k],b[k])
def name(n):
 return ''.join(t for i,t in enumerate('HSPF')if n&(1<<i)) or 'Current'
def verify(partial=False):
 assert __debug__
 led.self_test()
 meta=root/'metadata';lock=json.loads((meta/'freeze.json').read_text())
 assert dig(meta/'freeze.json')=='1bd968542ed6b062483b97b30f3d08a79728ac282522c366d67bb7302bb2a54a'
 for key,h in lock['digest'].items():
  if key.startswith('bin/'):continue
  assert dig(root/key)==h,key
 assert dig(root/'HHI/source/Lib/CommonLib/ST2Model.inl')==lock['model']
 q=rows('cases');cat=by(rows('catalog','metadata'),'case')
 assert collections.Counter(r['role']for r in q)=={'fit':32,'dev':7,'test':16}
 assert {t['case'] for t in q if t['role']=='test'}=={j[0]for j in cat}
 for a,b in itertools.combinations(q,2):
  if a['seq']==b['seq']and a['role']!=b['role']:
   assert max(int(a['start']),int(b['start']))>=min(int(t['start'])+int(t['frames'])for t in (a,b))
 fit=rows('reservoir');assert len(fit)==32*20
 assert all(int(x['sampled'])==min(4096,int(x['population']))for x in fit)
 banks=by(rows('banks'),'model','family')
 assert len(banks)==300
 for (model,g),v in banks.items():
  a=root/'models'/(v['mask']+'_'+g+'.txt')
  assert dig(a)==v['sha256']
  n,data=a.read_text().split('\n',1)
  st=[list(map(int,q.split()))for q in data.splitlines()]
  assert tuple(map(int,n.split()))==(int(v['trees']),len(st))
  assert 4*len(st)==int(v['bank_B'])
  def visit(j,k=0):
   x,key,y=st[j];assert k<=5
   if key==255:return j+1
   f=key&127;source=''if f<2 else'H'if f<34 else'S'if f<58 else'P'if f<84 else'F'
   assert (k or source) and source in model and f<100
   r=visit(j+1,k+1);assert r==j+y
   return visit(r,k+1)
  t=0
  for _ in range(int(v['trees'])):
   r=visit(t+1);assert r==t+st[t][2];t=r
  assert t==len(st)
 assert {k for k,v in banks.items()if not int(v['trees'])}=={('S','18'),('F','18'),('SF','18')}
 print('55 case roles, 300 banks and every branch verified')
 controls=rows('dev_bits');assert len(controls)==112 and all(v['role']=='dev' and v['scope']=='-1' for v in controls)
 src=rows('points');assert len(src)==5056
 vals=by(src,'cfg','seq','qp','model','scope')
 for v in src:
  b=cat[v['case'],];m=int(v['mask']);g=int(v['scope'])
  tag=hex(0xe800+m*32+g+1)if m else 'none'
  assert v['role']=='test' and name(m)==v['model']and tag==v['marker']and v['reference']==b['source']
  for k in ('start','frames','qp','ip'):assert v[k]==b[k]
  for c in 'yuv':same(v['test_psnr_'+c+'_db'],b[c])
  for src1,rate in [('ref_bits','anchor_rate_kbps'),('bits','test_rate_kbps')]:
   same(v[rate],int(v[src1])*int(b['fps'])/(1000*int(b['frames'])))
  r=vals[v['cfg'],v['seq'],v['qp'],'Current','-1']
  assert r['stream']==v['reference'] and int(v['bits'])-int(v['ref_bits'])==8*(int(v['bytes'])-int(r['bytes']))
  assert int(v['signal_bits'])==(0 if not m else 48 if v['cfg']=='RA'and v['seq']=='Johnny' else 24)
  if (v['model'],str(g))in [('S','18'),('F','18'),('SF','18')]:
   assert int(v['bits'])-int(r['bits'])==int(v['signal_bits'])
 def curve(c,seq,m,p,g,adj=False):
  pts=[]
  for rate in ('22','27','32','37'):
   z=dict(qp=int(rate),status='measured',anchor_record_status='pass',test_record_status='pass')
   for typ,model in [('test',m),('anchor',p)]:
    u=vals[c,seq,rate,model,'-1' if model=='Current' else g]
    a=cat[u['case'],]
    z[typ+'_rate_kbps']=(int(u['bits'])-(int(u['signal_bits']) if adj else 0))*int(a['fps'])/(int(a['frames'])*1000)
    for col in 'yuv':z[typ+'_psnr_'+col+'_db']=float(a[col])
   pts.append(z)
  result=led.sequence_result(pts);assert result['status']=='complete'
  return pts,result
 keys=['cfg','model','reference','scope']
 cand=by(rows('direct'),*keys);cur=by(rows('curves'),*keys,'seq');qp=by(rows('qp'),*keys,'seq','qp')
 assert len(cur)==1596 and len(qp)==6384 and len(cand)==798
 for key,val in cand.items():
  c,m,p,g=key
  cells=[]
  for s,cat0 in [('BQMall','C611'),('Johnny','E611')]:
   z,rr=curve(c,s,m,p,g);cells.append(rr)
   eq(cur[key+(s,)],rr);same(val[cat0],rr['bd_611_pct'])
   same(cur[key+(s,)]['header_free611'],curve(c,s,m,p,g,True)[1]['bd_611_pct'])
   for pt in z:eq(qp[key+(s,str(pt['qp']))],led.qp_result(z,pt['qp']))
  for f in led.BD:same(val[f],statistics.mean(r[f]for r in cells))
 for t in rows('backgrounds'):
  two=[curve(t['cfg'],s,t['joint'],t['base'],t['scope'])[1]for s in ('BQMall','Johnny')]
  for f in led.BD:same(t[f],statistics.mean(a[f]for a in two))
 for t in rows('shares'):
  same(sum(float(t[k+'_share_pp'])for k in 'HSPF'),t['joint_bd611_pct'])
 print('5,056 held-out points, 1,596 curves, 6,384 QP checks and 1,344 conditional comparisons verified')
 work=by(rows('work'),'cfg','scope','model')
 assert len(work)==630
 w=group(rows('test_work'),'cfg','mask')
 for (cfg,mask),events in w.items():
  assert len(events)==160
  for g in range(-1,20):
   r=work[cfg,str(g),name(int(mask))]
   act=[j for j in events if g<0 or j['family']==str(g)]
   ss=sum(int(t['regular'])for t in events)
   taps=sum(int(t['tests'])for t in act)
   cnt=sum(int(t['applied'])*int(banks[name(int(mask)),t['family']]['trees'])for t in act)
   same(r['tests_per_bin'],taps/ss);same(r['nodes_per_bin'],(taps+2*cnt)/ss)
   assert int(r['peak_observed'])<=int(r['tests_worst'])<=90
 assert len(rows('pilot'))==30 and all(len(t['recon'])==64 for t in rows('pilot'))
 native=by(rows('native'),'cfg','method');assert len(native)==10
 for (c,n),x in native.items():assert x['reconstruction']==native[c,'Current']['reconstruction']
 assert native['LB','Current']['stream']==native['LB','off']['stream']
 print('630 complexity summaries, 30 reconstruction and 10 native records verified')
 if partial:return
 records=rows('clock');assert len(records)==4000
 for t in records:
  k=vals[t['cfg'],t['seq'],t['qp'],'Current'if t['model']=='off'else t['model'],t['scope']]
  assert k['stream']==t['stream'] and t['status']=='0'and t['md5']==k['frames']
 for r in src:
  if r['validity']=='native MD5':assert any(t['case']==r['case'] and t['stream']==r['stream']for t in records)
 measured=group(records,'case','model','scope')
 per=by(rows('clock_points'),'case','model','scope')
 for (k,n,g),r in per.items():
  rr=measured[k,n,g]
  if n=='Current':rr=[v for v in measured[k,n,'-1']if v['kind']=='family'+g or g=='-1'and v['kind'].startswith('full')]
  if n not in ('off','Current')and g=='-1':rr=[v for v in rr if v['kind'].startswith('full')]
  assert len(rr)==int(r['rounds'])and len(rr)>0,(k,n,g)
  same(r['cpu'],statistics.median(float(u['cpu'])for u in rr))
  same(r['ref_cpu'],per[k,'Current',g]['cpu'])
  assert r['core']==per[k,'Current',g]['core']
 clk=by(rows('clock_summary'),'cfg','model','scope')
 for (cfg,n,g),x in clk.items():
  a=[q for (k,m,s),q in per.items()if m==n and s==g and q['cfg']==cfg]
  assert len(a)==8
  same(sum(float(t['cpu'])for t in a),x['cpu']);same(sum(float(t['ref_cpu'])for t in a),x['ref_cpu'])
  same(x['ratio_pct'],100*float(x['cpu'])/float(x['ref_cpu']))
 matrix=rows('matrix');assert len(matrix)==168 and len(rows('families'))==160
 for z in matrix:
  c,g,s,p=(z[k]for k in ('cfg','scope','source','other3'))
  x=work[c,g,s]
  for f in led.BD:
   same(z['solo_'+f],cand[c,s,'Current',g][f]);same(z['marg_'+f],cand[c,'HSPF',p,g][f])
  for a in ['tests_per_bin','nodes_per_bin','bank_B','edges_k','band_k','cbf_k']:
   same(z['solo_'+a],x[a]);same(z['marg_'+a],float(work[c,g,'HSPF'][a])-float(work[c,g,p][a]))
  same(z['solo_cpu_pct'],clk[c,s,g]['ratio_pct'])
  same(z['marg_cpu_pct'],100*float(clk[c,'HSPF',g]['cpu'])/float(clk[c,p,g]['cpu']))
 print('4,000 native decodes, 160 source/family pairs plus eight all-family results verified')
if __name__=='__main__':verify('--partial'in sys.argv)
