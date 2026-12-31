from meter import *
from itertools import combinations
def direct():
  led.self_test()
  cases=by(table('points'),'group','mask','case')
  old=by(rows(d/'results/atg_e10_mixed/ma1_cross/tasks.csv'),'task','model')
  full=by(table('summary'),'group','cfg','mask','base')
  x1=by([q for q in rows(d/'results/atg_e10_mixed/ma1_cross/points.csv')if q['arm']=='Merge'],'model','case')
  labels=set(q['tag']for q in old.values())
  x2=by([q for q in rows(d/'results/atg_e10_mixed/ma1/points.csv')if q['run']in labels],'run','case')
  src=by(rows(d/'results/atg_e10_mixed/ma1/catalog.csv'),'case');comparisons=[];parts=[];mats=[]
  for g in order:
   for cfg in cfs:
    for j in range(4):
     lab0=old[f'N{g}',str(j)]if j else {'tag':'Current'}
     base=lab0['tag']
     for i in ([mx(g)]if j else masks(g)[:-1]if g!=3 else masks(g)):
      if not j and i==32:continue
      mode=32 if not j else None
      col=dict(group=g,cfg=cfg,mask=i,method=name(g,i),legacy=j,reference=f'G{j}.Merge'if g==6 and j else base if j else'B')
      tests=[];previous=[];delta=[]
      for title in seqs:
       arr=[];archive=[]
       for qp in qps:
        key=next(k for k,v in cat.items()if v['config']==cfg and v['sequence']==title and int(v['qp'])==qp)
        q=cases[str(g),str(i),key]
        y=cases[str(g),'32',key]if not j else x1[str(j),key]if g==6 else x2[base,key]
        xbits=int(q['ref_bits'])
        prev=int(y['bits']);cur=int(q['bits'])
        assert xbits==int(y['anchor_bits']if g==6 and j else y['ref_bits'])
        assert q['reference']==(y['anchor_digest']if g==6 and j else src[key,]['source']if j else y['reference'])
        k=dict(qp=qp,status='measured',test_record_status='pass',anchor_record_status='pass')
        v=cat[key]
        for tag0,size in [('test',cur),('anchor',prev)]:
         k[tag0+'_rate_kbps']=size*int(v['fps'])/int(v['frames'])/1000
         for ch in 'yuv':k[tag0+'_psnr_'+ch+'_db']=float(q[ch])
        arr.append(k)
        archive.append(dict(k,test_rate_kbps=k['anchor_rate_kbps'],anchor_rate_kbps=float(q['anchor_kbps'])))
        delta.append(100*(cur/prev-1))
       rt=led.sequence_result(arr);ro=led.sequence_result(archive)
       assert rt['status']==ro['status']=='complete'
       parts.append(dict(**col,title=title,**{z:rt[z]for z in led.BD},old=ro['bd_611_pct']))
       tests.append(rt);previous.append(ro['bd_611_pct'])
      u=stats.mean(previous)
      if j:assert abs(u-float(lab0[cfg]))<1e-8
      new=full[str(g),cfg,str(i),'0']['bd_611_pct']
      comparisons.append(dict(**col,existing=u,current_result=new,**{z:stats.mean(r[z]for r in tests)for z in led.BD},BQMall=tests[0]['bd_611_pct'],Johnny=tests[1]['bd_611_pct'],wins=sum(h<0 for h in delta)))
    for a,b in combinations(bits(g),2):
     def value(k):return float(full[str(g),cfg,str(k),'0']['bd_611_pct'])
     first=value(a);second=value(b);joint=value(a|b)
     # Gain-positive log scale, only as a diagnostic for overlap.
     def h(t):return -100*math.log1p(t/100)
     mats.append(dict(group=g,cfg=cfg,first=name(g,a),second=name(g,b),left=first,right=second,joint=joint,after_left=full[str(g),cfg,str(a|b),str(a)]['bd_611_pct'],after_right=full[str(g),cfg,str(a|b),str(b)]['bd_611_pct'],interaction_log=h(joint)-h(first)-h(second)))
  write(tables/'direct.csv',comparisons);write(tables/'direct_curves.csv',parts);write(tables/'pairs.csv',mats)
  for g in order:
   for c in cfs:
    f=[q for q in comparisons if q['group']==g and q['cfg']==c and q['legacy']>0]
    print(g,c,round(float(f[0]['current_result']),4),[(round(q['existing'],4),round(q['bd_611_pct'],4))for q in f])
def mechanism():
  curves=table('summary');selected=[]
  for g in order:
   for c in cfs:
    if g==6:cases=[(7,1),(31,7),(31,23),(31,15),(31,24)]
    if g==4:cases=[(3,1),(3,2),(7,3),(15,7),(31,3),(31,15)]
    if g==2:cases=[(3,1),(7,3),(15,7),(15,3)]
    if g==5:cases=[(3,1),(7,3),(31,7),(31,15),(31,23)]
    if g==3:cases=[(3,1),(11,3),(15,11),(34,15)]
    for m,y in cases:
     q=next((r for r in curves if int(r['group'])==g and r['cfg']==c and int(r['mask'])==m and int(r['base'])==y),None)
     if q:selected.append(q)
  write(tables/'selected.csv',selected)
if __name__=='__main__':direct();mechanism()
