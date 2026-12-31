from front import *
import math
titles=['是否划分','划分方式','跳过标志','合并标志','合并索引','高级合并','预测模式','运动相关','根 CBF','分量 CBF','末位置','系数组显著性','系数显著性','系数幅值','LFNST','变换工具','符号预测','变换跳过残差','滤波与控制','其他语法']
def read(n):return rows(tables/(n+'.csv'))
def ix(rr,*keys):return {tuple(t[k] for k in keys):t for t in rr}
def bits():
 return [t for g in indices for s in ['A','B']for t in src(g,s)]
def combos(g):
 runs=plan(g)
 pairs=[(i,None,'vs_Current')for i in runs]
 pairs+=[(i,0,'vs_original') for i in runs if i!=0]
 pairs+=[(i,fullmap[g],'vs_refit') for i in extra(g)if i!=fullmap[g] and i not in (66,68)]
 pairs+=[(i,50,'vs_common')for i in range(51,50+len(ret[g]))]
 for i,j in [(3,1),(4,3),(6,4),(7,6),(0,7),(0,6),(0,4),(0,3),(0,1)]:pairs.append((i,j,'syntax_add'))
 if g==2:
  for i,j in [(70,57),(70,58),(56,55),(57,56),(58,57),(58,67),(0,66),(52,51),(55,52),(55,53),(56,59),(56,60)]:pairs.append((i,j,'feature_direct'))
 if g==1:
  for i,j in [(54,51),(54,52),(55,54),(55,56),(55,57),(56,54)]:pairs.append((i,j,'feature_direct'))
 if g==3:
  for i,j in [(55,51),(55,52),(55,56),(52,53),(55,57)]:pairs.append((i,j,'feature_direct'))
 return list({(x,y):t for x,y,t in pairs}.items())
def point_tables():
 led.self_test()
 allp=bits();assert len(allp)==2832
 pidx=ix(allp,'case','run');assert len(pidx)==2832
 art=[];qps=[];meanpt=[];curves=[];points=[]
 orig=ix([t for t in rows(meta/'m1points.csv')if t['variant'].startswith('prod') and t['anchor']=='ref'],'variant','case')
 for v in allp:
  g=int(v['group']);x=int(v['id']);k=v['case'];ct=cat[k];full=orig['prod'+str(g),k]
  assert full['anchor_sha256']==ct['source']==v['reference']
  if not x:
   assert int(v['bits'])==int(full['test_bits'])and v['stream']==full['test_sha256']
  assert x in plan(g)and v['run']==label(g,x)and int(v['sps'],16)==identifier(g,x)
  assert int(v['signal_bits'])==(48 if v['seq']=='Johnny' and v['cfg']=='RA'else 24)
  v0=pair(v)
  for comp in 'yuv':assert abs(v0[f'test_psnr_{comp}_db']-float(full[f'test_psnr_{comp}_db']))<1.e-7
  assert int(v['ref_bits'])==int(full['anchor_bits'])
  points.append({**v,**v0,'ip':ct['ip'],'start':ct['start']})
 for cfg in ['LB','RA']:
  for g in [1,2,3]:
   for (i,j),usage in combos(g):
    cand,ref=label(g,i),label(g,j)if j is not None else'Current'
    tag=dict(cfg=cfg,group=g,model=G[g],subject=i,candidate=cand,ref=ref,usage=usage)
    all_d=[];by=[];local=[]
    for seq in ['BQMall','Johnny']:
     keys=sorted((k for k,t in cat.items()if t['config']==cfg and t['sequence']==seq),key=lambda k:int(cat[k]['qp']))
     vals=[];norm=[];dr=[]
     for k in keys:
      v=pidx[k,cand];a=pidx[k,ref]if j is not None else None
      out=pair(v,a);vals.append(out)
      rate=100*(out['test_rate_kbps']/out['anchor_rate_kbps']-1)
      dr.append(rate);all_d.append(rate)
      neutral=out.copy()
      for pre,unit in [('test',v),('anchor',a)]:
       if unit:neutral[pre+'_rate_kbps']*=1-int(unit['signal_bits'])/int(unit['bits'])
      norm.append(neutral)
     res=led.sequence_result(vals);baseline=led.sequence_result(norm)
     assert res['status']==baseline['status']=='complete'
     out=dict(**tag,seq=seq,**res,noheader=baseline['bd_611_pct'],wins=sum(z<0 for z in dr),ties=sum(z==0 for z in dr))
     by.append(out);curves.append(out)
     for k,v,delta in zip(keys,vals,dr):
      q=led.qp_result(vals,v['qp']);assert not q['calculation_error']
      case=dict(**tag,seq=seq,case=k,raw_delta_pct=delta,**q)
      qps.append(case);local.append(case)
    for a in [22,27,32,37]:
     u=[v for v in local if v['qp']==a];assert len(u)==2
     meanpt.append(dict(**tag,qp=a,**{n:mean(u,n) for n in [*led.BD,'raw_delta_pct']}))
    art.append(dict(**tag,**{n:mean(by,n)for n in [*led.BD,'noheader']},BQMall=by[0]['bd_611_pct'],Johnny=by[1]['bd_611_pct'],wins=sum(b<0 for b in all_d),ties=sum(b==0 for b in all_d),worst=max(all_d),best=min(all_d)))
 for nm,z in [('points',points),('curves',curves),('qp',qps),('qp_mean',meanpt),('results',art)]:write(tables/(nm+'.csv'),z)
 log('tables',len(art),len(curves),len(qps),len(points))
def capacity():
 mask={};F={};arr=[]
 for g in indices:
  n=[0,151,286,354][g]
  F[g]=list(map(int,(meta/f'{g}_families.txt').read_text().split()))
  for line in (meta/f'{g}_restriction.txt').read_text().splitlines():
   key,*mm=map(int,line.split());assert len(mm)==n
   mask[g,key]=mm
  for x in plan(g):
   on=choices(g,x)
   active=[];mask0=mask.get((g,58 if x==67 else x),[63]*n)
   for j,f in enumerate(F[g]):
    if (on>>f)&1 and x!=68:active.append((j,f,mask0[j]))
   size=lambda j:32 if g==2 or g==3 and j<292 else 64
   activeB=sum(size(j)for j,f,u in active)
   packed=sum((1<<u.bit_count())*(4 if size(j)==32 else 8) for j,f,u in active)
   assert len(active)<=n
   arr.append(dict(group=g,id=x,run=label(g,x),title=description(g,x),physical_tables=n,eligible_tables=len(active),table_B=activeB,physical_weight_B=sum(size(j)for j in range(n)),conditions=sum(u.bit_count()for j,f,u in active),free_cells=sum(1<<u.bit_count()for j,f,u in active),constant_tables=sum(u==0 for j,f,u in active),packed_lower_B=(packed+7)//8))
 write(tables/'capacity.csv',arr)
 caps=ix([{k:str(v)for k,v in u.items()}for u in arr],'run');summary=[];pts=bits()
 for c in ('LB','RA'):
  for g in (1,2,3):
   for x in plan(g):
    n=label(g,x)
    a=[v for v in pts if v['cfg']==c and v['run']==n]
    assert len(a)==8
    cnt=lambda h:sum(int(q[h])for q in a)
    reg=cnt('regular');act=cnt('applied')
    fb=cnt('feedback')
    if x==68:act=fb
    fields=dict(cfg=c,**caps[n,],bins=reg,active=act,row_changes=cnt('changed'),feedback=fb,coverage_pct=100*act/reg,reads=cnt('reads'),tests=cnt('comparisons'),reads_per_bin=cnt('reads')/reg,checks_per_bin=cnt('comparisons')/reg,peak_tables=max(int(v['max_reads'])for v in a))
    summary.append(fields)
 write(tables/'work.csv',summary)
def summary(final):
 results=ix(read('results'),'cfg','candidate','ref')
 work=ix(read('work'),'cfg','run')
 clocks=ix(read('clock_summary'),'cfg','method')if final else{}
 def timing(c,n,ref='Current'):
  return clocks[c,n]['ratio_pct'if ref=='Current'else'vs_A8_pct'] if final else ''
 def info(c,n):return {key:work[c,n][key] for key in ('eligible_tables','table_B','free_cells','constant_tables','coverage_pct','reads_per_bin','checks_per_bin')}
 def pull(t,pre):return {pre+k:t[k] for k in [*led.BD,'BQMall','Johnny','wins','ties','noheader']}
 groups=[];isolated=[];refitted=[]
 for c in ('LB','RA'):
  for g in range(1,4):
   top=label(g,0);full=label(g,fullmap[g])
   master=results[c,top,'Current']
   for x in [1,2,3,4,5,6,7,0]:
    n=label(g,x);v=results[c,n,'Current']
    drop=results.get((c,n,top),{'bd_611_pct':0})
    groups.append(dict(cfg=c,group=g,model=G[g],run=n,title=description(g,x),**pull(v,''),loss_vs_A8=drop['bd_611_pct'],retained_pct=100*float(v['bd_611_pct'])/float(master['bd_611_pct']),time_pct=timing(c,n),time_vs_A8=timing(c,n,top),**info(c,n)))
   for i in range(20):
    n=label(g,10+i);j=label(g,30+i)
    v=results[c,n,'Current'];r=results[c,j,top]
    isolated.append(dict(cfg=c,group=g,family=i,syntax=titles[i],only=n,without=j,**pull(v,'solo_'),**pull(r,'loss_'),without_current=results[c,j,'Current']['bd_611_pct'],solo_cpu_pct=timing(c,n),off_vs_A8_time=timing(c,j,top),**info(c,n)))
   for x in extra(g):
    n=label(g,x)
    v=results[c,n,'Current'];y=results[c,n,top]
    r=results.get((c,n,full),{})
    refitted.append(dict(cfg=c,group=g,run=n,title=description(g,x),**pull(v,''),vs_original=y['bd_611_pct'],vs_refit=r.get('bd_611_pct',0 if n==full else ''),vs_common=results.get((c,n,label(g,50)),{}).get('bd_611_pct',''),time_pct=timing(c,n),time_vs_A8=timing(c,n,top),**info(c,n)))
 for path,records in [('bundles',groups),('families',isolated),('restricted',refitted)]:write(tables/(path+('.csv' if final else'_rd.csv')),records)
if __name__=='__main__':
 if 'rd'in sys.argv:point_tables();capacity()
 summary('timed'in sys.argv)
