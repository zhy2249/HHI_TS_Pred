from summ import *
import math
def read(n):return rows(tables/(n+'.csv'))
def ix(rr,*keys):return {tuple(r[a]for a in keys):r for r in rr}
def mean(a,k):return stats.mean(float(q[k])for q in a)
def profiles_summary():
 seal();led.self_test()
 axes=[];qp=[];direct=[];bits=[];bkg=[];armp=[];qp_avg=[]
 for cfg in ('LB','RA'):
  src=load(cfg)
  assert len(src)==8*316
  @lru_cache(None)
  def rd(m0,pa,g,title,noheader):
   arr=[]
   for q in [22,27,32,37]:
    v=src[title,q,m0,g];w=src[title,q,pa,g if pa else -1]
    assert v['reference']==w['reference']==caseindex[v['case']]['source'] and v['case']==w['case']
    point=rdrow(v,w,caseindex[v['case']])
    if noheader:
     for tag,t in [('anchor',w),('test',v)]:
      point[tag+'_rate_kbps']*=1-int(t['signal_bits'])/int(t['bits'])
    arr.append(point)
   a=led.sequence_result(arr);assert a['status']=='complete'and not a['imputed_points']
   return arr,a
  for title in ('BQMall','Johnny'):
   for q in [22,27,32,37]:
    for mask,g in profiles():
     v=src[title,q,mask,g];w=src[title,q,0,-1]
     assert (v['role'],int(v['start']),int(v['frames']))==('test',int(w['start']),int(w['frames']))
     assert v['marker']==to_id(mask,g)
     assert int(v['ref_bits'])==int(w['bits'])
     info=caseindex[v['case']]
     data=rdrow(v,w,info)
     bits.append(dict(**v,**{k:data[k]for k in ('anchor_rate_kbps','test_rate_kbps','test_psnr_y_db','test_psnr_u_db','test_psnr_v_db')},ip=info['ip'],validity='native MD5' if mask in prim or g==-1 else'inverse only'))
  for g in [-1,*range(20)]:
   combos=[(i,0)for i in range(1,16)]+[(15,15-i)for i in [1,2,4,8]]
   for child,parent in combos:
    scope='all' if g<0 else names[g]
    subject=codes[child] if not parent else codes[child^parent]
    category='marginal'if parent else'independent'if child in (1,2,4,8)else'joint'
    tag=dict(cfg=cfg,scope=g,syntax=scope,subject=subject,comparison=category,model=codes[child],reference=codes[parent])
    joins=[];deltas=[];pulled=[]
    for t in ['BQMall','Johnny']:
     part,r=rd(child,parent,g,t,False)
     _,r0=rd(child,parent,g,t,True)
     freq=[100*(q['test_rate_kbps']/q['anchor_rate_kbps']-1)for q in part]
     deltas.extend(freq)
     by=dict(**tag,seq=t,**r,header_free611=r0['bd_611_pct'],wins=sum(h<0 for h in freq))
     axes.append(by);joins.append(by)
     for q in (22,27,32,37):
      r=led.qp_result(part,q);assert not r['calculation_error']
      cand=src[t,q,child,g];ref=src[t,q,parent,g if parent else -1]
      rr=dict(**tag,seq=t,point_case=cand['case'],anchor_bits=ref['bits'],test_bits=cand['bits'],rate_delta_pct=100*(int(cand['bits'])/int(ref['bits'])-1),**r)
      pulled.append(rr);qp.append(rr)
    for q in (22,27,32,37):
     pick=[x for x in pulled if x['qp']==q]
     assert len(pick)==2
     qp_avg.append(dict(**tag,qp=q,**{k:mean(pick,k)for k in (*led.BD,'rate_delta_pct')}))
    direct.append(dict(**tag,**{k:mean(joins,k)for k in (*led.BD,'header_free611')},C611=joins[0]['bd_611_pct'],E611=joins[1]['bd_611_pct'],wins=sum(t<0 for t in deltas),ties=sum(t==0 for t in deltas),worst_pct=max(deltas),best_pct=min(deltas),mean_rate_pct=stats.mean(deltas)))
   for i in [1,2,4,8]:
    for bg in range(16):
     if bg&i:continue
     child=bg|i
     z=[rd(child,bg,g,t,False)[1]for t in ('BQMall','Johnny')]
     pair0=dict(cfg=cfg,scope=g,syntax=names[g]if g>=0 else'all',source=codes[i],base=codes[bg],joint=codes[child],**{k:mean(z,k)for k in led.BD},C611=z[0]['bd_611_pct'],E611=z[1]['bd_611_pct'])
     bkg.append(pair0)
   log('direct',cfg,g)
 assert len(bits)==5056 and len(axes)==1596 and len(qp)==6384 and len(direct)==798 and len(bkg)==1344
 for n,v in [('points',bits),('curves',axes),('qp',qp),('qp_mean',qp_avg),('direct',direct),('backgrounds',bkg)]:write(tables/(n+'.csv'),v)
def work():
 meta0=ix(read('banks'),'mask','family')
 perf=read('test_work')
 ka=ix([j for j in read('access')if j['scope']=='-1'],'case')
 assert len(ka)==16
 work=[]
 for cfg in ('LB','RA'):
  for h in range(1,16):
   rows0=[w for w in perf if w['cfg']==cfg and int(w['mask'])==h]
   assert len(rows0)==160
   kt=[ka[k,] for k,x in caseindex.items()if x['config']==cfg]
   reg=sum(int(q['regular'])for q in rows0)
   for f in range(-1,20):
    z=[q for q in rows0 if f==-1 or int(q['family'])==f]
    mm=[meta0[str(h),str(g)] for g in (range(20) if f==-1 else[f])]
    def get(p,field):return sum(int(v[field])for v in p)
    total=get(z,'regular');avail=get(z,'eligible');hit=get(z,'applied');reads=get(z,'tests')
    leaves=sum(int(r['applied'])*int(meta0[str(h),r['family']]['trees']) for r in z)
    m=sum(int(e['bank_B'])for e in mm);n=sum(int(e['trees']) for e in mm)
    a=max(int(x['max_checks'])for x in mm)
    assert max(int(v['max_used'])for v in z)<=a
    max_tr=max(int(x['trees']) for x in mm)
    ticks=get(z,'nonzero_tick')
    # Each executed tree reads a header, one node per comparison and one leaf. Row-map hits follow the tree sum.
    fetch=2*leaves+reads
    fe=1000/reg
    scope='all' if f==-1 else names[f]
    work.append(dict(cfg=cfg,scope=f,syntax=scope,model=codes[h],regular=reg,scope_bins=total,eligible=avail,applied=hit,coverage_pct=100*hit/total if total else 0,whole_pct=100*hit/reg,row_changes=get(z,'row_changes'),tests=reads,leaves=leaves,nodes=fetch,ratio_reads=ticks,tests_per_bin=reads/reg,nodes_per_bin=fetch/reg,trees_per_bin=leaves/reg,tests_per_active=reads/hit if hit else 0,nodes_per_active=fetch/hit if hit else 0,tests_worst=a,peak_observed=max(int(v['max_used'])for v in z),tree_count=n,trees_worst=max_tr,bank_B=m,index_B=len(mm)*5,shared_B=1750,active_model_B=1750+m+len(mm)*5,state_B=int(kt[0]['state_B']),history_k=1000 if h&1 else 0,edges_k=get(kt,'edges')*fe if h&10 else 0,cbf_k=get(kt,'residuals')*fe if h&2 else 0,band_k=get(kt,'bands')*fe if h&8 else 0,P_modes_k=get(kt,'P_modes')*fe if h&4 else 0))
 assert len(work)==630
 write(tables/'work.csv',work)
def timing():
 raw=read('clock')
 assert len(raw)==4000
 point=[];summary=[];paircost=[]
 for k,a in caseindex.items():
  lst=sorted([r for r in raw if r['case']==k],key=lambda x:int(x['position']))
  assert len(lst)==250 and len(set(r['core'] for r in lst))==1 and [int(z['position'])for z in lst]==list(range(250))
  assert all(int(r['md5'])==int(a['frames'])and not int(r['status']) for r in lst)
  for g in range(-1,20):
   group=[q for q in lst if q['kind'] in (['full1','full2','full3','full4'] if g<0 else['family'+str(g)])]
   cur=[q for q in group if int(q['arm'])==0]
   assert len(cur)==(4 if g<0 else 1)
   def cpu(v):return stats.median(float(s['cpu'])for s in v)
   for h in [0,*prim]+([-1]if g<0 else []):
    sub=[q for q in group if int(q['arm'])==h] if h>=0 else [q for q in lst if q['kind']=='off']
    assert len(sub)==(2 if h<0 else len(cur))
    point.append(dict(cfg=a['config'],case=k,seq=a['sequence'],qp=a['qp'],core=lst[0]['core'],scope=g,model=codes[h]if h>=0 else'off',rounds=len(sub),cpu=cpu(sub),ref_cpu=cpu(cur),ratio_pct=100*cpu(sub)/cpu(cur),lo=min(float(z['cpu']) for z in sub),hi=max(float(z['cpu'])for z in sub),peak_kib=max(int(q['kib'])for q in sub)))
 idx=ix(point,'case','scope','model')
 for c in ('LB','RA'):
  for g in range(-1,20):
   for h in prim+([-1] if g<0 else[]):
    model=codes[h]if h>=0 else'off'
    part=[r for r in point if r['cfg']==c and r['scope']==g and r['model']==model];assert len(part)==8
    def ratio(s):return 100*sum(t['cpu']for t in s)/sum(t['ref_cpu']for t in s)
    peak=max(part,key=lambda z:z['ratio_pct'])
    z=dict(cfg=c,scope=g,model=model,ratio_pct=ratio(part),C_pct=ratio(part[:4]),E_pct=ratio(part[4:]),worst=peak['case'],worst_pct=peak['ratio_pct'],cpu=sum(t['cpu']for t in part),ref_cpu=sum(t['ref_cpu']for t in part),peak_kib=max(r['peak_kib']for r in part))
    assert all(q['seq']=='BQMall'for q in part[:4])and all(q['seq']=='Johnny'for q in part[4:])
    if g<0 and h>0:
     order=[100*sum(float(t['cpu'])for t in raw if t['cfg']==c and t['kind']==f'full{rnd}'and int(t['arm'])==h)/sum(float(t['cpu'])for t in raw if t['cfg']==c and t['kind']==f'full{rnd}'and int(t['arm'])==0)for rnd in range(1,5)]
     z.update(round_low_pct=min(order),round_high_pct=max(order))
    else:z.update(round_low_pct='',round_high_pct='')
    summary.append(z)
   for h in (1,2,4,8):
    for k,a in caseindex.items():
     if a['config']!=c:continue
     full,before,single,ref=[idx[k,g,codes[i]]for i in (15,15-h,h,0)]
     paircost.append(dict(cfg=c,scope=g,source=codes[h],case=k,Current=ref['cpu'],standalone=single['cpu'],other3=before['cpu'],joint=full['cpu'],standalone_pct=100*single['cpu']/ref['cpu'],marginal_pct=100*full['cpu']/before['cpu']))
 write(tables/'clock_points.csv',point);write(tables/'clock_summary.csv',summary);write(tables/'paired_clock.csv',paircost)
def matrix(final):
 timingdata=ix(read('clock_summary'),'cfg','scope','model')if final else {}
 wr=ix(read('work'),'cfg','scope','model')
 direct=ix(read('direct'),'cfg','scope','model','reference')
 bg=read('backgrounds');out=[]
 for cfg in ('LB','RA'):
  for scope in map(str,range(-1,20)):
   for h in (1,2,4,8):
    n=codes[h];by=codes[15-h]
    a,b=direct[cfg,scope,n,'Current'],direct[cfg,scope,'HSPF',by]
    wo,joint,ref=[wr[cfg,scope,t]for t in [n,'HSPF',by]]
    tag=dict(cfg=cfg,scope=scope,syntax=a['syntax'],source=n,other3=by)
    z={**tag,'support':'active' if int(wo['applied'])else 'no observed input' if not int(wo['eligible'])else 'no selected split'}
    for p,d0 in [('solo_',a),('marg_',b)]:
     for x in [*led.BD,'header_free611','C611','E611','wins','ties','worst_pct']:z[p+x]=d0[x]
    if final:
     clk,jt,other=[timingdata[cfg,scope,v]for v in (n,'HSPF',by)]
     z.update(solo_cpu_pct=clk['ratio_pct'],marg_cpu_pct=100*float(jt['cpu'])/float(other['cpu']),joint_cpu_pct=jt['ratio_pct'],parent_cpu_pct=other['ratio_pct'])
    z.update(coverage_pct=wo['coverage_pct'],whole_pct=wo['whole_pct'],scope_bins=wo['scope_bins'],active=wo['applied'])
    for v in ['tests_per_bin','nodes_per_bin','bank_B','tree_count','tests_worst','history_k','edges_k','cbf_k','band_k','P_modes_k']:
     z['solo_'+v]=wo[v];z['marg_'+v]=float(joint[v])-float(ref[v])
    r=[float(t['bd_611_pct']) for t in bg if (t['cfg'],t['scope'],t['source'])==(cfg,scope,n)]
    assert len(r)==8
    z.update(context_wins=sum(q<0 for q in r),context_best=min(r),context_worst=max(r))
    out.append(z)
 assert len(out)==168
 write(tables/('matrix.csv'if final else'draft.csv'),out)
 if final:write(tables/'families.csv',[q for q in out if q['scope']!='-1'])
if __name__=='__main__':
 if 'rd'in sys.argv:profiles_summary()
 if 'work'in sys.argv:work()
 if 'clock'in sys.argv:timing()
 if 'matrix'in sys.argv:matrix('clock'in sys.argv)
