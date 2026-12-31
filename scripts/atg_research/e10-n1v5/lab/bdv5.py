from env5 import *
import math
sys.path.insert(0,str(root/'ledger'))
import ts_results_ledger as led
qps=[22,27,32,37];seqs=['BQMall','Johnny'];bits=[1,2,4]
def results():
 led.self_test()
 totals=[];curves=[];means=[];qpdata=[];fx=[];pairs=[];ledger={};direct=[];best=[]
 pts=ix(read('points')+read('prior'),'cfg','seq','qp','method')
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
  opts=[q['version']for q in read('models')]
  old=[q['method']for q in read('prior')];old=list(dict.fromkeys(old))
  for v in opts+old:
   comp(c,v)
  for v in opts:
   for other in opts+old:
    if other!=v:comp(c,v,other,'direct')
 for k,x in [('summary',totals),('curves',curves),('qp',qpdata),('qp_mean',means)]:write(tables/(k+'.csv'),x)
 print('comparisons',len(totals),len(curves),len(qpdata))
if __name__=='__main__':
 prior=[]
 for v in rows(v4/'tables/points.csv'):
  if int(v['mode']) in (227,427,620):prior.append(dict(v,method='V4_'+v['mode']))
 write(tables/'prior.csv',prior)
 results()
