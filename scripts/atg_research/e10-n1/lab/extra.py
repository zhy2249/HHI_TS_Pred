from effect import *
def additional():
 points={(q['case'],int(q['mask'])):q for q in rows(tables/'bvi_points.csv')}
 raw0=rows(meta/'catalog.csv');comparisons=[];curve=[]
 for c in cfs:
  for j in methods:
   for m in range(32):
    if j&m:continue
    new=j|m
    lead=dict(cfg=c,branch=name(j),baseline=m,before=name(m),after=name(new),mask=new)
    avg=[]
    for title in titles:
     qq=[];changes=[]
     for v in raw0:
      if c!=v['config']or title!=v['sequence']:continue
      t=dict(qp=int(v['qp']),status='measured',test_record_status='pass',anchor_record_status='pass')
      for mode,tag in [(m,'anchor'),(new,'test')]:
       r=points[v['case'],mode]
       t[tag+'_rate_kbps']=float(r['rate_kbps'])
       for h in 'yuv':t[tag+'_psnr_'+h+'_db']=float(r[h])
      qq.append(t);changes.append(t['test_rate_kbps']/t['anchor_rate_kbps'])
     v=led.sequence_result(qq)
     assert v['status']=='complete'
     avg.append(dict(**lead,title=title,**{s:v[s]for s in led.BD},wins=sum(q<1 for q in changes)))
    curve.extend(avg)
    comparisons.append(dict(**lead,**{s:stats.mean(q[s]for q in avg)for s in led.BD},BQMall=avg[0][led.BD[-1]],Johnny=avg[1][led.BD[-1]],wins=sum(q['wins']for q in avg)))
 write(tables/'marginal.csv',comparisons);write(tables/'marginal_curves.csv',curve)
 summ=index(rows(tables/'summary.csv'),'cfg','kind','candidate','reference')
 x=[]
 for c in cfs:
  for j in methods:
   v=[p for p in comparisons if p['cfg']==c and p['branch']==name(j)]
   assert len(v)==16
   w=min(v,key=lambda p:p['bd_611_pct']);t=max(v,key=lambda p:p['bd_611_pct'])
   a=[p['bd_611_pct']for p in v]
   full=summ[c,'last_in','bvi31','bvi'+str(31-j)]
   assert abs(v[-1]['bd_611_pct']-float(full['bd_611_pct']))<1e-8
   x.append(dict(cfg=c,branch=name(j),solo=a[0],last_in=a[-1],better=sum(q<0 for q in a),both_better=sum(max(q['BQMall'],q['Johnny'])<0 for q in v),mean=stats.mean(a),median=stats.median(a),best=w['bd_611_pct'],best_base=w['before'],worst=t['bd_611_pct'],worst_base=t['before']))
   print(c,name(j),x[-1]['better'],x[-1]['both_better'],*(round(r,4)for r in [a[0],a[-1],stats.median(a),max(a)]))
 write(tables/'range.csv',x)
 lis=[]
 for i in [*range(1,33)]:
  for c in cfs:
   a=summ[c,'single_or_joint','bvi'+str(i),'bvi0'];v=summ[c,'prior_same_scope','prior'+str(i),'prior0']
   h=summ[c,'train_transfer','bvi'+str(i),'prior'+str(i)]
   lis.append(dict(cfg=c,mask=i,name=name(i),bvi=a['bd_611_pct'],old=v['bd_611_pct'],bvi_vs_old=h['bd_611_pct'],BQMall=h['BQMall'],Johnny=h['Johnny'],wins=h['wins']))
 write(tables/'transfer.csv',lis)
 out=[]
 for prior in (True,False):
  first=rows(tables/'traces.csv') if prior else rows(tables/'bvi_sources.csv')
  peaks=index(rows(tables/'bvi_verified.csv'),'case');reservoir=rows((root/'prior'if prior else tables)/'reservoir.csv')
  jobs=[q for q in first if q.get('role','fit')=='fit']
  for cg in ['LB','RA','all']:
   k0=[i for i,q in enumerate(jobs)if cg=='all' or q.get('cfg',q.get('config'))==cg]
   fs=set();seq=set();qps=cc.Counter();n=0;tot=0
   for i in k0:
    q=jobs[i];f=int(q['frames']);start=int(q.get('start','0'));key=q.get('seq',q.get('title'))
    seq.add(key);fs.update((key,t)for t in range(start,start+f));tot+=f
    n+=int(q['n1'] if prior else peaks[q['case'],]['n1']);qps['qp'+q['qp']]+=1
   subset=[q for q in reservoir if int(q['index'])in k0]
   assert sum(int(q['population'])for q in subset)==n
   out.append(dict(cohort='R1' if prior else'R2',cfg=cg,titles=len(seq),cases=len(k0),frames=tot,unique_positions=len(fs),events=n,sampled=sum(int(q['sampled'])for q in subset),**dict(sorted(qps.items()))))
 write(tables/'training.csv',out)
if __name__=='__main__':additional()
