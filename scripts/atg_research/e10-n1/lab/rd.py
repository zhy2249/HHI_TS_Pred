from core import *
from emit import name
sys.path.insert(0,str(root/'ledger'))
import ts_results_ledger as led
from math import factorial as fac
cfs=['LB','RA'];qps=[22,27,32,37];titles=['BQMall','Johnny']
methods=[1,2,4,8,16];focus=methods+[3,12,15,31,32]
def index(v,*keys):
 a={tuple(q[k] for k in keys):q for q in v};assert len(a)==len(v);return a
def pct(f):return '{:+.4f}%'.format(float(f)).replace('-','−')
def compute():
 led.self_test()
 raw=[]
 for zone in ['bvi','prior']:
  for r in rows(tables/(zone+'_points.csv')):
   r.update(selector=zone+str(r['mask']))
   raw.append(r)
 pts=index(raw,'selector','cfg','seq','qp')
 assert len(raw)==1056
 # Same windows and PSNR. Use MA1's frozen split-only references for direct comparisons.
 a1=[r for r in rows(root.parent/'e10-ma1/tables/points.csv')if r['run'] in ('G1_A1','G2_A1','G3_A1')]
 assert len(a1)==48
 for r in a1:
  key=pts['bvi0',r['cfg'],r['seq'],r['qp']]
  assert key['stream']==r['reference']and key['bits']==r['ref_bits'] and key['case']==r['case']
  new=dict(key,rate_kbps=r['test_rate_kbps'],bits=r['bits'],signal_bits=r['signal_bits'],stream=r['stream'])
  pts[r['run'],r['cfg'],r['seq'],r['qp']]=new
 writes=[];curves=[];results=[];singles=[];means=[]
 def compare(cfg,kind,x,y):
  identity=dict(cfg=cfg,kind=kind,candidate=x,reference=y)
  sl=[];set0=[];deltas=[]
  for title in titles:
   zz=[];noflag=[];rates=[]
   for qp in qps:
    a=pts[x,cfg,title,str(qp)];b=pts[y,cfg,title,str(qp)]
    rec=dict(qp=qp,status='measured',test_record_status='pass',anchor_record_status='pass')
    ref=dict(rec)
    assert a['case']==b['case'] and all(a[c]==b[c]for c in 'yuv')
    for tag,t in [('test',a),('anchor',b)]:
     v=float(t['rate_kbps']);rec[tag+'_rate_kbps']=v
     ref[tag+'_rate_kbps']=v*(1-int(t['signal_bits'])/int(t['bits']))
     for c in 'yuv':ref[tag+'_psnr_'+c+'_db']=rec[tag+'_psnr_'+c+'_db']=float(t[c])
    zz.append(rec);noflag.append(ref);rates.append(100*(int(a['bits'])/int(b['bits'])-1))
   v=led.sequence_result(zz);w=led.sequence_result(noflag)
   assert v['status']==w['status']=='complete' and not v['imputed_points']
   sub=dict(**identity,title=title,**v,header_free=w['bd_611_pct'],wins=sum(z<0 for z in rates))
   curves.append(sub);sl.append(sub);deltas+=rates
   for qp,delta in zip(qps,rates):
    entry=led.qp_result(zz,qp)
    assert not entry['calculation_error']
    k=dict(**identity,title=title,delta_pct=delta,**entry)
    singles.append(k);set0.append(k)
  for qp in qps:
   r0=[q for q in set0 if q['qp']==qp]
   assert len(r0)==2
   means.append(dict(**identity,qp=qp,**{h:stats.mean(q[h]for q in r0)for h in [*led.BD,'delta_pct']}))
  result=dict(**identity,**{h:stats.mean(q[h]for q in sl)for h in [*led.BD,'header_free']},BQMall=sl[0]['bd_611_pct'],Johnny=sl[1]['bd_611_pct'],wins=sum(z<0 for z in deltas),worst=max(deltas))
  results.append(result);return result['bd_611_pct']
 for c in cfs:
  direct={0:0}
  for i in range(1,33):
   direct[i]=compare(c,'single_or_joint','bvi'+str(i),'bvi0')
   compare(c,'prior_same_scope','prior'+str(i),'prior0')
   compare(c,'train_transfer','bvi'+str(i),'prior'+str(i))
   if i!=32:compare(c,'control','bvi'+str(i),'bvi32')
  for j in methods:
   change=compare(c,'last_in','bvi31','bvi'+str(31-j))
   av=sum(fac(i.bit_count())*fac(4-i.bit_count())/120*(direct[i|j]-direct[i])for i in range(32)if not(i&j))
   writes.append(dict(cfg=c,mask=j,branch=name(j),solo=direct[j],without=direct[31-j],last_in=change,mean_order_pp=av))
  assert abs(sum(z['mean_order_pp'] for z in writes if z['cfg']==c)-direct[31])<1e-8
  for i,j in [(3,1),(3,2),(12,4),(12,8),(15,3),(15,12),(31,3),(31,12),(31,16),(31,7),(31,11),(15,7),(15,11),(15,13),(15,14)]:
   compare(c,'conditional','bvi'+str(i),'bvi'+str(j))
  for g in (1,2,3):
   for i in (3,12,15,31):compare(c,'MA1','bvi'+str(i),f'G{g}_A1')
  print(c,'best descriptive',[(name(i),round(direct[i],4))for i in sorted(direct,key=direct.get)[:6]])
 for nm,a in [('summary',results),('curves',curves),('qp',singles),('qp_mean',means),('contribution',writes)]:
  write(tables/(nm+'.csv'),a);print(nm,len(a))
 for w in writes:print(*[w['cfg'],w['branch']],*(pct(w[k])for k in ['solo','last_in','mean_order_pp']))
 for q in results:
  if q['kind']=='single_or_joint' and int(q['candidate'][3:])in focus:
   print(q['cfg'],name(int(q['candidate'][3:])),*[pct(q[h])for h in ['bd_611_pct','BQMall','Johnny']],q['wins'])
if __name__=='__main__':compute()
