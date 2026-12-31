from nx import *
import math
sys.path.insert(0,str(root/'ledger'))
import ts_results_ledger as led
cfs=['LB','RA'];qps=[22,27,32,37];seqs=['BQMall','Johnny']
def fmt(v):return f'{float(v):+.4f}%'.replace('-','−')
def bits(g):return [1<<j for j in range(len(letters[g]))]
def shell(g):
 led.self_test()
 totals=[];curves=[];means=[];qpdata=[]
 pts=by(rows(tables/f'points{g}.csv'),'cfg','seq','qp','mask')
 def comp(c,i,j,key):
  desc=dict(group=g,cfg=c,mask=i,method=name(g,i),base=j,reference=name(g,j),kind=key)
  xx=[];dd=[];nn=[]
  for title in seqs:
   changes=[];curve=[];raw=[]
   for q in qps:
    z=dict(qp=q,status='measured',test_record_status='pass',anchor_record_status='pass')
    w=dict(z);a,b=[pts[c,title,str(q),str(h)]for h in (i,j)]
    assert a['case']==b['case']and a['reference']==b['reference']
    for tag0,t in [('test',a),('anchor',b)]:
     v=float(t['rate_kbps'])
     z[tag0+'_rate_kbps']=v
     w[tag0+'_rate_kbps']=v*(1-int(t['signal_bits'])/int(t['bits']))
     for ch in 'yuv':z[tag0+'_psnr_'+ch+'_db']=w[tag0+'_psnr_'+ch+'_db']=float(t[ch])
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
  totals.append(r);return r['bd_611_pct']
 values=[]
 for c in cfs:
  solo={0:0}
  for i in masks(g):
   solo[i]=comp(c,i,0,'vs_Current')
  for j in bits(g):
   a=[];share=0
   for b in range(mx(g)+1):
    if b&j:continue
    if not b:gain=solo[j]
    else:gain=comp(c,b|j,b,'add_'+name(g,j))
    a.append(gain)
    share+=(solo[b|j]-solo[b])/(len(letters[g])*math.comb(len(letters[g])-1,b.bit_count()))
   values.append(dict(group=g,cfg=c,mask=j,method=name(g,j),title=branches[g][j.bit_length()-1],solo=solo[j],last_in=a[-1],backgrounds=len(a),benefit=sum(z<0 for z in a),best=min(a),median=stats.median(a),worst=max(a),share_pp=share))
  if g==3:comp(c,34,15,'add_root')
  assert abs(sum(q['share_pp'] for q in values if q['cfg']==c)-solo[mx(g)])<1e-7
  print('N'+str(g),c,'single,all,B',[(name(g,j),round(solo[j],4))for j in [*bits(g),mx(g),32]],'best',min((round(h,5),name(g,i))for i,h in solo.items()if 0<i<=mx(g)),flush=True)
 for k,q in [('summary',totals),('curves',curves),('qp',qpdata),('qp_mean',means),('effects',values)]:write(tables/f'{k}{g}.csv',q)
def merge():
 for key in ['points','work','summary','curves','qp','qp_mean','effects']:
  a=sum([rows(tables/f'{key}{g}.csv')for g in order],[])
  log(key,len(a));write(tables/(key+'.csv'),a)
if __name__=='__main__':
 for g in order:
  while not(tables/f'points{g}.csv').exists():time.sleep(3)
  shell(g)
 merge()
