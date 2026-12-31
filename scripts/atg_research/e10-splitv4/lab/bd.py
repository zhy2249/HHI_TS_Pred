from scope import *
import math
sys.path.insert(0,str(root/'ledger'))
import ts_results_ledger as led
qps=[22,27,32,37];seqs=['BQMall','Johnny'];bits=[1,2,4]
def older():
 keys=['R0_G3_N1','R1_G3_N1','R0_G2_N1','R2_N1','R3_N1','NT_N1']
 ar=[]
 for r in rows(er/'tables/points.csv'):
  if r['method']in keys:
   ar.append(dict(cfg=r['cfg'],seq=r['title'],qp=r['qp'],method=r['method'],case=r['case'],rate_kbps=r['rate'],bits=r['bits'],signal_bits=r['header_bits'],y=r['y'],u=r['u'],v=r['v'],reference=r['source'],stream=r['digest']))
 assert len(ar)==6*16
 write(tables/'history.csv',ar)
def results():
 led.self_test()
 totals=[];curves=[];means=[];qpdata=[];fx=[];pairs=[];ledger={};direct=[];best=[]
 pts=ix(read('points')+read('history'),'cfg','seq','qp','method')
 def comp(c,i,j='Current',key='direct'):
  if (c,i,j)in ledger:return ledger[c,i,j]['bd_611_pct']
  desc=dict(cfg=c,candidate=i,reference=j,kind=key)
  xx=[];dd=[];nn=[]
  for title in seqs:
   changes=[];curve=[];raw=[]
   for q in qps:
    z=dict(qp=q,status='measured',test_record_status='pass',anchor_record_status='pass')
    w=dict(z);a,b=[pts[c,title,str(q),h]for h in (i,j)]
    assert a['case']==b['case']and a['reference']==b['reference']==cat[a['case']]['source']
    for tag0,t in [('test',a),('anchor',b)]:
     v=float(t['rate_kbps']);u=cat[t['case']]
     assert abs(v-int(t['bits'])*int(u['fps'])/1000/int(u['frames']))<1e-7
     z[tag0+'_rate_kbps']=v
     w[tag0+'_rate_kbps']=v*(1-int(t['signal_bits'])/int(t['bits']))
     for ch in 'yuv':
      assert abs(float(t[ch])-float(u[ch]))<1e-7
      z[tag0+'_psnr_'+ch+'_db']=w[tag0+'_psnr_'+ch+'_db']=float(t[ch])
    curve.append(z);raw.append(w);changes.append(100*(int(a['bits'])/int(b['bits'])-1))
   q0=led.sequence_result(curve);q1=led.sequence_result(raw)
   assert q0['status']==q1['status']=='complete' and not q0['imputed_points']
   x=dict(**desc,title=title,**q0,header_free=q1['bd_611_pct'],wins=sum(y<0 for y in changes))
   curves.append(x);xx.append(x);dd+=changes
   for q,diff in zip(qps,changes):
    v=led.qp_result(curve,q);assert not v['calculation_error']
    t=dict(**desc,title=title,delta_pct=diff,**v);qpdata.append(t);nn.append(t)
  fields=[*led.BD,'header_free']
  for q in qps:
   v=[a for a in nn if a['qp']==q];assert len(v)==2
   means.append(dict(**desc,qp=q,**{j:stats.mean(r[j]for r in v)for j in [*led.BD,'delta_pct']}))
  r=dict(**desc,**{j:stats.mean(a[j]for a in xx)for j in fields},BQMall=xx[0]['bd_611_pct'],Johnny=xx[1]['bd_611_pct'],wins=sum(t<0 for t in dd),worst=max(dd))
  totals.append(r);ledger[c,i,j]=r
  return r['bd_611_pct']
 for c in cfgs:
  cmp=lambda i,k=0,what='direct':comp(c,prof(i),prof(k),what)
  for i in modes:cmp(i)
  for h in dict.fromkeys(q['method']for q in read('history')):comp(c,h,key='prior')
  for g in range(1,7):
   for b in range(5):
    ms=list(valid(g,b));ref=600+10*b
    ids=[modegroup(g,b,z)for z in ms]
    if not ids:continue
    for i in ids:
     m=mask(i)
     if b and g!=6:cmp(i,ref,'vs_V3')
     if b>=2:
      comp(c,prof(i),'R0_G3_N1','vs_M1')
      if b>=3 or m in (0,1,2,4,7):
       for j in ('R1_G3_N1','R0_G2_N1','R2_N1','R3_N1','NT_N1'):comp(c,prof(i),j,'earlier')
     if g!=6 and b==2:
      w=modegroup(g,1,m)
      if w in modes:cmp(i,w,'other_three_heads')
     if b==1 and g in (1,2):
      cmp(i,modegroup(g,0,m),'add_V3_inputs')
     if g in (1,2,3,4,5):
      for fg in (1,2,3,4,5):
       j=modegroup(fg,b,m)
       if j in modes and i!=j:cmp(i,j,'precision_or_capacity')
     if b in (3,4) and g in (1,2,3,4,5) and modegroup(g,2,m)in modes:
      cmp(i,modegroup(g,2,m),'remove_inputs')
      cmp(modegroup(g,2,m),i,'add_inputs')
     if 0 in ms and m:cmp(i,ids[0],'vs_no_extra')
    if len(ms)<8:continue
    for m0 in range(8):
     for m1 in range(8):
      if m0!=m1:cmp(ids[m1],ids[m0],'subset')
    aug=dict(cfg=c,architecture=families[g],background=sets[b])
    for m0 in bits:
     vals=[];wins=[];share=0
     for bg in range(8):
      if bg&m0:continue
      k=ids[bg];i=ids[bg|m0];stat=cmp(i,k);w=ledger[c,prof(i),prof(k)]['wins']
      term=(cmp(i)-cmp(k))/(3*math.comb(2,bg.bit_count()))
      direct.append(dict(**aug,add=name(m0),before=name(bg),ref=k,mode=i,increment=stat,wins=w,attribution_pp=term))
      vals.append(stat);wins.append(w);share+=term
     fx.append(dict(**aug,add=name(m0),solo=cmp(ids[m0]),first=vals[0],last=vals[-1],shapley_pp=share,improve=sum(v<0 for v in vals),wins=sum(wins),best=min(vals),worst=max(vals)))
    assert abs(sum(q['shapley_pp']for q in fx if all(q[k]==v for k,v in aug.items()))-(cmp(ids[7])-cmp(ids[0])))<1e-7
    for x,y in itertools.combinations(bits,2):
     pairs.append(dict(**aug,pair=name(x+y),interaction_pp=cmp(ids[x+y])-cmp(ids[x])-cmp(ids[y])+cmp(ids[0]),first_after_second=cmp(ids[x+y],ids[y]),second_after_first=cmp(ids[x+y],ids[x])))
    best.append(dict(**aug,mode=min(ids,key=lambda k:cmp(k)),bd=min(cmp(k)for k in ids)))
    print(c,g,b,*(round(cmp(i),4)for i in ids))
  for g in (1,2,3,4,5):
   for b in (0,1,2,3,4):
    for m in (0,1,2,3,4,5,6,7):
     i=modegroup(g,b,m)
     if i not in modes:continue
     if b>0 and modegroup(g,0,m) in modes:cmp(i,modegroup(g,0,m),'vs_extra_only')
     if b in (3,4)and m==7 and modegroup(g,2,1) in modes:cmp(i,modegroup(g,2,1),'vs_frequency')
     if b in (3,4)and m==7 and modegroup(g,3,7) in modes and b==4:cmp(modegroup(g,3,7),i,'add_V')
  for i in (620,630,640):
   compare=[p for p in rows(v3/'tables/overview.csv')if int(p['mode'])=={620:63,630:43,640:35}[i]][0] if 'again'in sys.argv or __name__=='__main__'else None
   if compare is not None:assert abs(cmp(i)-float(compare[c]))<1e-9
 for k,x in [('summary',totals),('curves',curves),('qp',qpdata),('qp_mean',means),('increments',direct),('effects',fx),('pairs',pairs),('best',best)]:write(tables/(k+'.csv'),x)
 log('integrated',len(totals),len(curves),len(qpdata),len(direct))
if __name__=='__main__':
 older();results()
