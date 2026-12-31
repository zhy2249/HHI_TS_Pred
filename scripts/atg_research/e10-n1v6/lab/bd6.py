from scope6 import *
import math
sys.path.insert(0,str(root/'ledger'))
import ts_results_ledger as led
qps=[22,27,32,37];seqs=['BQMall','Johnny'];bits=[1,2,4]
def results(z):
 led.self_test()
 totals=[];curves=[];means=[];qpdata=[];fx=[];pairs=[];ledger={};direct=[];best=[]
 data=read(z+'points');pts=ix(data,'cfg','seq','qp','method')
 def comp(c,i,j='Current',key='direct'):
  if (c,i,j)in ledger:return ledger[c,i,j]['bd_611_pct']
  desc=dict(cfg=c,candidate=i,reference=j,kind=key)
  xx=[];dd=[];nn=[]
  for title in seqs:
   changes=[];curve=[];raw=[]
   for q in qps:
    z=dict(qp=q,status='measured',test_record_status='pass',anchor_record_status='pass')
    w=dict(z);a,b=[pts[c,title,str(q),h]for h in (i,j)]
    assert a['case']==b['case']and a['reference']==b['reference']
    for tag0,t in [('test',a),('anchor',b)]:
     v=float(t['rate_kbps']);u=t
     assert abs(v-int(t['bits'])*int(u['fps'])/1000/int(u['frames']))<1e-7
     z[tag0+'_rate_kbps']=v
     w[tag0+'_rate_kbps']=v*(1-int(t['signal_bits'])/int(t['bits']))
     for ch in 'yuv':
      assert abs(float(t[ch])-float(b[ch]))<1e-7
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
  r=dict(**desc,**{j:stats.mean(a[j]for a in xx)for j in fields},seq1=seqs[0],bd1=xx[0]['bd_611_pct'],seq2=seqs[1],bd2=xx[1]['bd_611_pct'],wins=sum(t<0 for t in dd),worst=max(dd))
  totals.append(r);ledger[c,i,j]=r
  return r['bd_611_pct']
 for c in cfgs:
  opts=sorted(set(q['method'] for q in data if q['mode']!='0'))
  seqs=sorted(set(q['seq']for q in data if q['cfg']==c));assert len(seqs)==2
  for v in opts:
   comp(c,v)
   for u in opts:
    if v!=u:comp(c,v,u)
 for k,x in [('summary',totals),('curves',curves),('qp',qpdata),('qp_mean',means)]:write(tables/(z+k+'.csv'),x)
 log('calculated',z,len(totals),len(curves),len(qpdata))
if __name__=='__main__':
 for z in sys.argv[1:]or ['','hold_']:results(z)
