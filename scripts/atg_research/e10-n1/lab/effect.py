from rd import *
from emit import name
def alias(i):return 'fallback' if i==-1 else 'macro0' if i==-2 else name(i)
allm=[0,-1,-2]+list(range(1,33))
def summarize_time():
 v=rows(tables/'timings.csv');sch=rows(tables/'schedule.csv')
 assert len(v)==len(sch)==2400
 z=index(v,'case','ord')
 for a in sch:
  w=z[a['case'],a['ord']]
  assert all(w[i]==a[i]for i in a)and w['status']=='0'
  assert int(w['verified'])==(32 if w['cfg']=='LB'else 33)
 grouped=cc.defaultdict(list)
 for q in v:
  if q['round']!='W':grouped[q['cfg'],q['case'],int(q['mask'])].append(q)
 rr=[];sumc=[];rounds=[];timepoints=[]
 for cfg in cfs:
  seq=[q['case'] for q in rows(meta/'catalog.csv')if q['config']==cfg];assert len(seq)==8
  for m in allm:
   pt=[]
   for k in seq:
    base,cur,fall,off=(grouped[cfg,k,j]for j in (0,m,-1,-2))
    assert len(base)==12 and len(cur)==(12 if m==0 else 4) and len({r['core']for r in cur+base+fall+off})==1
    def med(b,i=None):return stats.median(float(v['cpu'])for v in b if i is None or v['round']==str(i))
    def vals(r):return [100*med(cur,i)/med(r,i)for i in range(1,5)]
    va=vals(base);lo=min(va);hi=max(va);kib=max(int(q['kib'])for q in cur)
    q=dict(cfg=cfg,case=k,seq=cur[0]['seq'],qp=cur[0]['qp'],core=cur[0]['core'],mask=m,name=alias(m),cpu=med(cur),ref_cpu=med(base),ratio=100*med(cur)/med(base),vs_fallback=100*med(cur)/med(fall),vs_off=100*med(cur)/med(off),min_round=lo,max_round=hi,kib=kib,**{f'R{i}':va[i-1] for i in range(1,5)})
    pt.append(q);timepoints.append(q)
   for i in range(1,5):
    ref=sum(med(grouped[cfg,k,0],i)for k in seq);now=sum(med(grouped[cfg,k,m],i)for k in seq)
    rounds.append(dict(cfg=cfg,mask=m,name=alias(m),round=i,ratio=100*now/ref,cpu=now,ref=ref))
   run=[q['ratio']for q in rounds[-4:]]
   worst=max(pt,key=lambda q:q['ratio'])
   def ratio(qp=None,title=None,ref=0):
    cells=[p for p in pt if (qp==None or p['qp']==str(qp))and(title==None or title==p['seq'])]
    return 100*sum(t['cpu']for t in cells)/sum(med(grouped[cfg,t['case'],ref])for t in cells)
   sumc.append(dict(cfg=cfg,mask=m,method=alias(m),cpu=sum(t['cpu']for t in pt),ref=sum(t['ref_cpu']for t in pt),ratio=ratio(),vs_fallback=ratio(ref=-1),vs_off=ratio(ref=-2),min_round=min(run),max_round=max(run),C=ratio(title='BQMall'),E=ratio(title='Johnny'),**{'Q'+str(i):ratio(qp=i)for i in qps},worst=worst['case'],worst_pct=worst['ratio'],kib=max(t['kib']for t in pt)))
  rr.extend([q for q in v if q['cfg']==cfg and q['method']=='Current'and q['round']!='W'])
 write(tables/'clock_points.csv',timepoints);write(tables/'rounds.csv',rounds);write(tables/'clock_summary.csv',sumc)
 jit=[]
 for cfg in cfs:
  a=[q for q in rr if q['cfg']==cfg];d=[]
  for q in a:
   med=stats.median(float(z['cpu']) for z in a if z['case']==q['case'])
   d.append(100*float(q['cpu'])/med)
  assert len(d)==96
  p=stats.quantiles(d,n=10,method='inclusive')
  jit.append(dict(cfg=cfg,count=len(d),P10=p[0],P50=stats.median(d),P90=p[8]))
 write(tables/'jitter.csv',jit)
 for q in sumc:
  if q['mask']in [-1,-2,1,2,3,4,8,11,12,15,16,31,32]:
   print(q['cfg'],q['method'],*(round(q[u],2) for u in ['ratio','min_round','max_round','worst_pct','vs_fallback']))
def compute_hw():
 bm=rows(tables/'banks.csv')
 org=rows(tables/'bvi_work.csv');info={x['case']:x for x in rows(meta/'catalog.csv')}
 rr=[];wr=[]
 for c in cfs:
  allq=[q for q in org if info[q['case']]['config']==c]
  for m in range(1,33):
   regs=[t for t in allq if int(t['mask'])==m]
   ref=[t for t in allq if t['mask']=='0']
   targets=[t for t in bm if int(t['mask'])==m];assert len(targets)==4 and len(regs)==32
   def tot(rows,col):return sum(float(t[col])for t in rows)
   n1=int(tot(regs,'regular'));active=int(tot(regs,'active'))
   allbin=int(tot([t for t in regs if t['kind']=='0'],'reg_total'))
   tags=bool(m&20);pix=bool(m&24);neigh=bool(m&17)
   for fi,k in enumerate(['SplitFlag','SplitQtFlag','SplitHvFlag','Split12Flag']):
    v0=[q for q in ref if int(q['kind'])==fi];v1=[q for q in regs if int(q['kind'])==fi]
    t0=tot(v0,'range_cost');t1=tot(v1,'range_cost')
    wr.append(dict(cfg=c,mask=m,method=name(m),target=k,events=int(tot(v1,'regular')),applied=int(tot(v1,'active')),changed=int(tot(v1,'change')),base_bits=t0,model_bits=t1,local_reduction_pct=100*(1-t1/t0),saved_bits=t0-t1,checks=tot(v1,'tests')/tot(v1,'regular')))
   rr.append(dict(cfg=c,mask=m,method=name(m),branches=int(tot(targets,'trees')),nodes=int(tot(targets,'nodes')),node_B=int(tot(targets,'bytes')),logical_B=int(tot(targets,'bytes'))+32+388,shape_map=tags,texture_motion=pix,spatial=neigh,regular=allbin,split_events=n1,active=active,applied_pct=100*active/n1,change=int(tot(regs,'change')),tests_per_N1=tot(regs,'tests')/n1,tests_per_any=tot(regs,'tests')/allbin,max_tests=max(int(q['max_checks'])for q in regs),leaves_per_N1=tot(regs,'leaf_reads')/n1,leaves_per_any=tot(regs,'leaf_reads')/allbin,split_cost=tot(regs,'range_cost'),current_split_cost=tot(ref,'range_cost')))
 write(tables/'resources.csv',rr);write(tables/'symbols.csv',wr)
 for q in wr:
  if q['mask']in [1,2,4,8,16,31]and q['target']=='SplitFlag':
   u=[t for t in wr if t['mask']==q['mask']and t['cfg']==q['cfg']]
   print(q['cfg'],q['method'],*(round(r['local_reduction_pct'],2)for r in u),round(100*q['saved_bits']/sum(t['saved_bits']for t in u),2))
if __name__=='__main__':
 compute_hw()
 if 'cpu'in sys.argv:summarize_time()
