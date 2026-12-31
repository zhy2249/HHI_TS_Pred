from tally import *
import choices as ch
def clearclock():
 raw=get('cpu0');a=cc.defaultdict(list)
 assert sum(bool(t['recon']) for t in raw)==8
 for v in raw:
  if int(v['round'])>1:
   assert not v['recon']
   a[v['id'],v['case']].append(v)
 def med(u,k,j=0):return stats.median(float(t['cpu']) for t in a[u,k] if not j or int(t['round'])==j)
 ans=[];ps=[]
 for h in get('time0'):
  u=h['id'];c=h['cfg'];ks=[k for k in cat if cat[k]['config']==c]
  z=[]
  for k in ks:
   v=a[u,k];assert len(v)==(6 if u=='Current' else 3)
   x=dict(id=u,cfg=c,case=k,core=v[0]['core'],time=med(u,k),ref=med('Current',k),cpu=100*med(u,k)/med('Current',k))
   z.append(x);ps.append(x)
  times=[100*sum(med(u,k,j) for k in ks)/sum(med('Current',k,j)for k in ks)for j in range(2,5)]
  t=sum(x['time']for x in z);r=sum(x['ref']for x in z);w=max(z,key=lambda x:x['cpu'])
  ans.append(dict(id=u,cfg=c,rounds=len(a[u,ks[0]]),ratio=100*t/r,time=t,ref=r,low=min(times),high=max(times),worst=w['case'],peak=w['cpu'],before=h['ratio']))
 write(tables/'time_clean.csv',ans);write(tables/'elapsed_clean.csv',ps)
def update():
 pts=get('hold_points');profiles={};titles=cc.defaultdict(list);a={};out=[]
 for r in pts:
  h=r['method'];k=r['case'];c=r['cfg'];num=int(r['frames']);fps=int(r['fps'])
  assert {'LB':32,'RA':33}[c]==num and k not in cat
  if k not in profiles:
   profiles[k]=dict(r,config=c,sequence=r['seq'])
   if r['seq'] not in titles[c]:titles[c].append(r['seq'])
   a['Current',k]=dict(r,bits=r['ref_bits'],header=0)
  assert (h,k)not in a
  a[h,k]=r
  out.append(dict(r,rate=int(r['bits'])*fps/num/1000,ref_rate=int(r['ref_bits'])*fps/num/1000))
 assert len(profiles)==16 and len(pts)==3360
 write(tables/'hold_detail.csv',out)
 # Use exactly the same PCHIP, decimal input, QPs and component weights as the original window.
 summary=[];cs=[];byid={idstr(u):u for u in [*info,'Current']}
 try:
  ch.cat=profiles
  for r in get('direct'):
   u,v,c=map(r.get,('trial','ref','cfg'))
   names0=sorted(titles[c]);assert len(names0)==2
   b=[getcurve(a,byid[u],byid[v],c,t) for t in names0]
   cs.extend(dict(trial=u,ref=v,cfg=c,**e)for e in b)
   summary.append(dict(trial=u,ref=v,cfg=c,**{z:stats.mean(e[z] for e in b)for z in metrics},wins=sum(e['wins']for e in b),seq1=names0[0],seq2=names0[1],s1=b[0][metrics[-1]],s2=b[1][metrics[-1]]))
 finally:ch.cat=cat
 write(tables/'hold_curves.csv',cs);write(tables/'hold_direct.csv',summary)
 for q in summary:
  if q['trial']in ('X3','X5','C-六项','X2') and q['ref']in ['Current','C-六项','X3']:
   print(*[q[x]for x in ['trial','ref','cfg','wins']],*[round(q[s],5)for s in ['bd_611_pct','s1','s2']])
if __name__=='__main__':
 clearclock()
 if (tables/'hold_points.csv').exists():update()
