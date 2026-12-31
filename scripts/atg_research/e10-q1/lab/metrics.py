from qbase import *
sys.path.insert(0,str(root/'ledger'))
import ts_results_ledger as led
from functools import lru_cache
panels=['main','hold','extra','later','LBC','LBE','LB7','RAC']
sets=cc.defaultdict(lambda:cc.defaultdict(list))
for k,a in cases.items():
 for w in [a['window'],*a['pools'].split()]:sets[w,a['cfg']][a['seq']].append(k)
def contrasts():
 d=[('N','N'),('Q','Q'),('Full','Full'),('Full','N'),('Full','Q'),('Q','Empty'),('N','Empty'),('Full','Empty')]
 for a in menu:d.append((a['name'],'Current'))
 for g in active:
  u=qlabel(g)
  d+=[(u,'Empty'),('Full','Full-'+u),('Full-'+u,'Full'),('Full-'+u,'N'),('Q','Q-'+u),('N+'+u,'N'),('Full','N+'+u)]
 for tag in 'ABCD':
  u='Set'+tag
  d+=[(u,'Empty'),(u,'Q'),('Q',u),('N+'+u,'Full'),('Full','N+'+u),('N+'+u,'N')]
 for i,j in zip('ABC','BCD'):
  for a in ('','N+'):d.append((a+'Set'+j,a+'Set'+i))
 return list(dict.fromkeys(d))
def go():
 data=idx(get('points'),'name','case')
 assert len(data)==len(menu)*64
 seqout=[];means=[];qp=[];curves={}
 @lru_cache(None)
 def one(u,v,ls,only=None):
  z=[];wins=ties=0
  for k in ls:
   q=int(cases[k]['qp']);a=data[u,k]if only in (None,q)else data[v,k];b=data[v,k]
   assert a['source']==b['source']==cases[k]['source']
   wins+=int(a['bits'])<int(b['bits']);ties+=int(a['bits'])==int(b['bits'])
   r=dict(qp=q,status='measured',test_record_status='pass',anchor_record_status='pass')
   for pre,x in [('test',a),('anchor',b)]:
    r[pre+'_rate_kbps']=float(x['rate'])
    for j in 'yuv':
     assert x[j]==cases[k][j];r[pre+'_psnr_'+j+'_db']=float(x[j])
   z.append(r)
  assert sorted(t['qp']for t in z)==[22,27,32,37]
  r=led.sequence_result(z);assert r['status']=='complete'and not r['imputed_points']
  return dict(**{k:r[k]for k in led.BD},wins=wins,ties=ties)
 for u,v in contrasts():
  for (w,c),byseq in sets.items():
   head=dict(trial=u,ref=v,scope=w,cfg=c);tmp=[]
   for seq,ks in byseq.items():
    r=one(u,v,tuple(ks));tmp.append(r);seqout.append(dict(**head,seq=seq,**r))
    if w in ('main','hold','extra','later'):
     for z in [22,27,32,37]:
      t=one(u,v,tuple(ks),z);qp.append(dict(**head,seq=seq,qp=z,**t))
   x=dict(**head,count=len(tmp),**{k:stats.mean(r[k]for r in tmp) for k in led.BD},wins=sum(r['wins']for r in tmp),ties=sum(r['ties']for r in tmp))
   means.append(x);curves[u,v,w,c]=x
 def bd(n,r,w,c):return curves[real(n),real(r),w,c]['bd_611_pct']
 result=[]
 for f in F:
  n=qlabel(f)
  for w,c in sets:
   out=dict(f=f,name=n,syntax=tags[f],scope=w,cfg=c,solo=bd(n,'Current',w,c),same_header=bd(n,'Empty',w,c)if f!=12 else 0,add_N=bd('N+'+n,'N',w,c),last_Q=bd('Q','Q-'+n,w,c),last_Full=bd('Full','Full-'+n,w,c),remove=bd('Full-'+n,'Full',w,c))
   x=curves['Full',real('Full-'+n),w,c]
   out.update(wins=x['wins'],ties=x['ties'],points=x['count']*4)
   result.append(out)
   if w=='main':print(n,c,*[round(out[x],5)for x in ['solo','same_header','add_N','last_Q','last_Full']],out['wins'],out['ties'])
 for q in rows(T/'supplement386/direct.csv'):
  if q['ref']=='Current':
   assert abs(bd('Full','Current',q['scope'],q['cfg'])-float(q['bd_611_pct']))<1e-10
 for n,r in [('Empty','Current'),('N','Current'),('Q','Current'),('Full','N'),('SetA','Current'),('SetB','Current'),('SetC','Current'),('SetD','Current'),('N+SetA','Full'),('N+SetB','Full'),('N+SetC','Full'),('N+SetD','Full')]:
  print(n,r,*[round(bd(n,r,w,c),5)for w,c in [('main','LB'),('main','RA'),('LB7','LB'),('RAC','RA')]])
 for name,items in [('curves',seqout),('direct',means),('decomp',result),('qp',qp)]:write(tables/(name+'.csv'),items)
if __name__=='__main__':led.self_test();go()

