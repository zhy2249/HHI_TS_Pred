from price import *
sys.path.insert(0,str(root/'ledger'))
import ts_results_ledger as led
from functools import lru_cache
panels=['main','hold','extra','later','LBC','LBE','LB7','RAC']
sets=cc.defaultdict(lambda:cc.defaultdict(list))
for k,a in cases.items():
 for w in [a['window'],*a['pools'].split()]:sets[w,a['cfg']][a['seq']].append(k)

def contrasts():
 d=[]
 def add(a,b):
  if a not in links or b not in links:return
  d.append((real(a),real(b)))
 for q in menu:
  n=q['name'];add(n,'Current')
  if '-'in n:
   t,kind=n.split('-')
   add(n,'R-'+kind)
   if q['scope']=='1':add(n,'R-F');add(n,'Rest')
   if kind in ('06','14','Pair','F'):
    for v in ['S','K','J','Lock']:add(n,v+'-'+kind)
 for t in ['R']+taglist:
  F0=t+'-F';P0=t+'-Pair'
  for j in ('06','14'):
   add(P0,t+'-'+j)
   add(F0,t+'-No'+j)
   add(F0,t+'-Only'+j)
   add(F0,'R-No'+j)
   add(t+'-No'+j,'Rest')
   add(t+'-Only'+j,'R-F')
  for g in groups:
   for i in range(4):
    add(subname(t,g,15),subname(t,g,15^(1<<i)))
    add(subname(t,g,15^(1<<i)),subname(t,g,15))
 for a in ('S','K','L','T','Lock','V','P','G'):
  for b in ('Equal','Abs','Alone','Gate','Sign','A','U','O','D','B','R','V','H'):
   for x in ['F','Pair','06','14']:add(a+'-'+x,b+'-'+x)
 for x in ('F','Pair'):
  for a in ('SK','KS','ST','TS'):add(a+'-'+x,'R-'+x)
 return list(dict.fromkeys(d))
def go(preview=False):
 suffix='main_' if preview else ''
 data=idx(get(suffix+'points'),'name','case')
 assert len(data)==len(menu)*(16 if preview else 64)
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
   if preview and w!='main':continue
   head=dict(trial=u,ref=v,scope=w,cfg=c);tmp=[]
   for seq,ks in byseq.items():
    r=one(u,v,tuple(ks));tmp.append(r);seqout.append(dict(**head,seq=seq,**r))
    if not preview and w in ('main','hold','extra','later') and v in ('Current','R-F','R-Pair','R-06','R-14','R-Q','Rest','Lock-06','Lock-14','Lock-Pair'):
     for z in [22,27,32,37]:
      t=one(u,v,tuple(ks),z);qp.append(dict(**head,seq=seq,qp=z,**t))
   x=dict(**head,count=len(tmp),**{k:stats.mean(r[k]for r in tmp) for k in led.BD},wins=sum(r['wins']for r in tmp),ties=sum(r['ties']for r in tmp))
   means.append(x);curves[u,v,w,c]=x
 def bd(n,r,w,c):return curves[real(n),real(r),w,c]['bd_611_pct']
 groupsummary=[];sub=[]
 for w,c in sets:
  if preview and w!='main':continue
  for m0 in menu:
   s=m0['name'];old='R-'+s.split('-',1)[1]if '-'in s else 'Current'
   if old not in links:old='R-F'if m0['scope']=='1'else 'Current'
   old=real(old);x=curves[s,'Current',w,c];y=curves[s,old,w,c]
   z=dict(name=s,id=m0['id'],scope=w,cfg=c,n=m0['n'],bytes=m0['weight_B'],vs_current=x['bd_611_pct'],ref=old,delta=y['bd_611_pct'],wins=y['wins'],ties=y['ties'],points=y['count']*4)
   groupsummary.append(z)
  for t in ('R','S','K'):
   for f in groups:
    for task in range(4):
     s=subname(t,f,1<<task);orig=subname('R',f,1<<task);all0=subname(t,f,15);off=subname(t,f,15^(1<<task))
     sub.append(dict(tag=t,f=f,slot=task,title=parts[f][task],scope=w,cfg=c,solo=real(s),all=real(all0),off=real(off),standalone=bd(s,'Current',w,c),vs_old=bd(s,orig,w,c),last=bd(all0,off,w,c),remove=bd(off,all0,w,c)))
 for n,ref in [('R-06','Current'),('R-14','Current'),('R-F','Current')]:
  old=tab[n,]['origin']
  for r in q1('direct'):
   if r['trial']==old and r['ref']==ref and (not preview or r['scope']=='main'):
    assert abs(float(r['bd_611_pct'])-bd(n,ref,r['scope'],r['cfg']))<1e-9
 for name,data0 in [('direct',means),('curves',seqout),('summary',groupsummary),('parts',sub),('qp',qp)]:write(tables/(suffix+name+'.csv'),data0)
 for t in ['R']+taglist+['SK','KS','ST','TS']:
  for k in ['06','14','Pair','F']:
   u=t+'-'+k
   if u not in links:continue
   print(u,*[round(bd(u,b,'main',c),5)for b in ['Current','R-'+k]for c in cfgs],flush=True)
if __name__=='__main__':led.self_test();go('preview'in sys.argv)
