from params import *
import math
sys.path.insert(0,str(root/'ledger'))
import ts_results_ledger as led
qps=[22,27,32,37];seqs=['BQMall','Johnny'];bits=[1,2,4,8,16]
def older():
 keys=['R0_G3_N1','R1_G3_N1','R0_G2_N1','R2_N1','R3_N1','NT_N1']
 ar=[]
 for r in rows(n/'tables/bvi_points.csv'):
  if int(r['mask'])>0:
   ar.append(dict(cfg=r['cfg'],seq=r['seq'],qp=r['qp'],method='old_'+name(int(r['mask'])),case=r['case'],rate_kbps=r['rate_kbps'],bits=r['bits'],signal_bits=r['signal_bits'],y=r['y'],u=r['u'],v=r['v'],reference=r['reference'],stream=r['stream']))
 for r in rows(er/'tables/points.csv'):
  if r['method']in keys:
   ar.append(dict(cfg=r['cfg'],seq=r['title'],qp=r['qp'],method=r['method'],case=r['case'],rate_kbps=r['rate'],bits=r['bits'],signal_bits=r['header_bits'],y=r['y'],u=r['u'],v=r['v'],reference=r['source'],stream=r['digest']))
 assert len(ar)==38*16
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
  for i in range(1,65):comp(c,prof(i))
  for h in dict.fromkeys(q['method']for q in read('history')):comp(c,h,key='past')
  for v in variants:
   def name0(m):return v+'_'+name(m)if m else'Current'
   sov={0:0.}
   for m in range(1,33):
    k=name0(m)
    sov[m]=comp(c,k)
    comp(c,k,'old_'+name(m),'vs_prev')
    if v=='L':comp(c,k,'H_'+name(m),'table_vs_high')
    if m!=32:comp(c,k,name0(32),'vs_context')
    if m in (31,3,5,7,9,10,11,12,13,14,15,23)or m in bits:
     for h in ['R0_G3_N1','R1_G3_N1','R0_G2_N1','R2_N1','R3_N1','NT_N1']:
      comp(c,k,h,'other_models')
   for j in bits:
    inc=[];shap=0;cond=-1
    for b in range(32):
     if b&j:continue
     t=name0(b|j);base=name0(b)
     g=comp(c,t,base,'add_'+name(j))
     comp(c,name0(b if b else 32),t,'remove_'+name(j))
     inc.append(g)
     share=(sov[b|j]-sov[b])/(5*math.comb(4,b.bit_count()))
     shap+=share
     direct.append(dict(cfg=c,variant=v,add=name(j),before=name(b),prior=b,after=b|j,model=t,base=base,increment=g,attribution_pp=share,wins=ledger[c,t,base]['wins']))
    a=ledger[c,name0(j),'Current']
    fx.append(dict(cfg=c,variant=v,branch=name(j),mask=j,method=name0(j),task=longs[j.bit_length()-1],independent=sov[j],C=a['BQMall'],E=a['Johnny'],vs_common=comp(c,name0(j),name0(32)),last=inc[-1],shapley_pp=shap,positive=sum(z<0 for z in inc),negative=sum(z>0 for z in inc),median=stats.median(inc),best=min(inc),worst=max(inc)))
   for a,b in [(3,15),(7,15),(3,11),(3,31),(3,12),(12,15),(5,15),(8,11),(9,15),(1,15),(13,29)]:
    comp(c,name0(b),name0(a),'span')
    comp(c,name0(a),name0(b),'span')
   for m0 in range(1,31):
    comp(c,name0(m0),name0(31),'vs_joint')
    comp(c,name0(31),name0(m0),'to_joint')
   assert abs(sum(a['shapley_pp']for a in fx if a['cfg']==c and a['variant']==v)-sov[31])<1e-8
   for a,b in itertools.combinations(bits,2):
    pairs.append(dict(cfg=c,variant=v,a=name(a),b=name(b),together=name0(a|b),bd=sov[a|b],a_after_b=comp(c,name0(a|b),name0(b)),b_after_a=comp(c,name0(a|b),name0(a)),interaction_pp=sov[a|b]-sov[a]-sov[b]+sov[32]))
   for j in range(1,6):
    mm=min((m for m in range(1,32)if m.bit_count()==j),key=sov.get)
    best.append(dict(cfg=c,variant=v,size=j,mask=mm,method=name0(mm),bd=sov[mm]))
   print(c,v,'solo+all+B',[(name(j),round(sov[j],4))for j in bits+[31,32]],'min',min((sov[j],name(j))for j in range(1,32)))
 for k,x in [('summary',totals),('curves',curves),('qp',qpdata),('qp_mean',means),('increments',direct),('effects',fx),('pairs',pairs),('best',best)]:write(tables/(k+'.csv'),x)
 log('verified metrics',len(totals),len(curves),len(qpdata),len(direct))
if __name__=='__main__':
 if 'again'not in sys.argv:older()
 results()
