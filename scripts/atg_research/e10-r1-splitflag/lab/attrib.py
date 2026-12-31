from play import *
import rate
def attribution():
 t=fixed(members['T9',]['keys']);core=t&ci;removed=ci-core;incoming=t&ai
 assert len(core)==26 and len(incoming)==len(removed)==4
 extra=[];known={frozenset(core):'T9-C',frozenset(t):'T9',frozenset(ci):'C',frozenset(incoming):'T9-A'}
 def register(u,h):
  u=frozenset(u)
  if u in known:return known[u]
  j=len(extra)+1
  extra.append(dict(**arm(150+j,h,u,role='diagnostic'),sps=f'0x{0xb800+j:04X}',origin='',scope_name='SF',parent='C'))
  known[u]=h;return h
 subset={};names0=[];edges=[]
 for label,bank in [('in',sorted(incoming)),('out',sorted(removed))]:
  for mask in range(16):
   take={b for j,b in enumerate(bank) if mask>>j&1}
   subset[label,mask]=register(core|take,label+str(mask))
   names0.append(dict(series=label,mask=mask,id=subset[label,mask],added=list0(take)))
  for j,b0 in enumerate(bank):
   single=register({b0},names[b0]+'-only')
   for mask in range(16):
    if mask>>j&1:continue
    edges.append(dict(series=label,table=names[b0],single=single,before=mask,after=mask+(1<<j),test=subset[label,mask+(1<<j)],ref=subset[label,mask]))
 for r in extra:r.update({k:str(v)for k,v in r.items()})
 write(tables/'diag_plan.csv',extra);write(tables/'diag_sets.csv',names0)
 p0=meta/'diag.list';emit([arm(65535,'Current',set())]+extra,p0)
 def lane(i):return sum((play(k,i*2,extra,'diag',p0,lambda r:False) for k in list(windows)[i::2]),[])
 with cf.ThreadPoolExecutor(2)as th:points=sum(th.map(lane,range(2)),[])
 write(tables/'diag_points.csv',points)
 use=[v for v in get('points')if v['short'] in ('A','B','C','T9','T9-A','T9-C')]+get('diag_points')
 data=idx(use,'short','case');accounts=[];record0=[];cache={}
 def bd(h,r,d,c):
  key=(h,r,d,c)
  if key in cache:return cache[key]
  seqdata=cc.defaultdict(list)
  for k in windows:
   a=data[h,k];b=data[r,k]if r!='Current'else dict(a,rate=a['ref_rate'])
   if a['window']!=d or a['cfg']!=c:continue
   z=dict(qp=int(a['qp']),test_record_status='pass',anchor_record_status='pass',status='measured')
   for x,t0 in [('test',a),('anchor',b)]:
    z[x+'_rate_kbps']=float(t0['rate'])
    for j in 'yuv':z[x+'_psnr_'+j+'_db']=float(t0[j])
   seqdata[a['seq']].append(z)
  v0=[]
  for seq,zz in seqdata.items():
   ans=rate.led.sequence_result(zz);assert ans['status']=='complete'and not ans['imputed_points']
   record0.append(dict(test=h,ref=r,window=d,cfg=c,seq=seq,**{q:ans[q]for q in rate.led.BD}))
   v0.append(ans['bd_611_pct'])
  assert len(v0)==2;cache[key]=stats.mean(v0);return cache[key]
 measured=[]
 for d in rate.wds:
  for c in rate.cfgs:
   for a0 in extra:bd(a0['short'],'Current',d,c)
   for r in edges:
    q=r['test'];ref0=r['ref'];after=bd(q,'Current',d,c);before=bd(ref0,'Current',d,c)
    measured.append(dict(**r,window=d,cfg=c,single_bd=bd(r['single'],'Current',d,c),direct=bd(q,ref0,d,c),step=after-before,weight=1/(4*math.comb(3,r['before'].bit_count()))))
   for name,bank in [('in',incoming),('out',removed)]:
    ss=0.
    for b0 in sorted(bank):
     v=[t0 for t0 in measured if t0['window']==d and t0['cfg']==c and t0['table']==names[b0]]
     assert len(v)==8
     shap=sum(q['step']*q['weight']for q in v);ss+=shap
     accounts.append(dict(window=d,cfg=c,series=name,table=names[b0],alone=v[0]['single_bd'],on26=v[0]['direct'],added_last=v[-1]['direct'],wins=sum(h['direct']<0 for h in v),shapley_pp=shap))
    assert abs(ss-bd(subset[name,15],'Current',d,c)+bd('T9-C','Current',d,c))<1e-8
 write(tables/'diag_curves.csv',record0);write(tables/'diag_margins.csv',measured);write(tables/'diag_attribution.csv',accounts)
 print('diagnostic',len(extra),len(points),len(measured),len(accounts))
if __name__=='__main__':attribution()
